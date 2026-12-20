"""S3 and Transcribe helpers. Recipes are saved as JSON in S3 (or ./data if no bucket is set)."""
import json
import os
import pathlib
import time

import boto3

REGION = os.getenv("AWS_REGION", "us-east-1")
BUCKET = os.getenv("S3_BUCKET", "")
LANGS = [l.strip() for l in os.getenv("TRANSCRIBE_LANGUAGES", "hi-IN,en-IN").split(",") if l.strip()]
LOCAL_DIR = pathlib.Path(os.getenv("LOCAL_DATA_DIR", "data"))

_s3 = None
_transcribe = None

MEDIA_FORMATS = {"mp3": "mp3", "mp4": "mp4", "m4a": "mp4", "wav": "wav", "flac": "flac",
                 "ogg": "ogg", "webm": "webm", "weba": "webm", "amr": "amr"}


def s3():
    global _s3
    if _s3 is None:
        _s3 = boto3.client("s3", region_name=REGION)
    return _s3


def transcribe():
    global _transcribe
    if _transcribe is None:
        _transcribe = boto3.client("transcribe", region_name=REGION)
    return _transcribe


# ---------- audio + transcription ----------

def upload_audio(recipe_id: str, data: bytes, filename: str, content_type: str) -> str:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else "webm"
    if ext not in MEDIA_FORMATS:
        raise ValueError(f"Unsupported audio type .{ext}. Use mp3, m4a, wav, ogg, flac or webm.")
    key = f"audio/{recipe_id}.{ext}"
    s3().put_object(Bucket=BUCKET, Key=key, Body=data, ContentType=content_type or "application/octet-stream")
    return key


def start_transcription(recipe_id: str, audio_key: str) -> str:
    job = f"andaaz-se-{recipe_id}"
    ext = audio_key.rsplit(".", 1)[-1]
    params = dict(
        TranscriptionJobName=job,
        Media={"MediaFileUri": f"s3://{BUCKET}/{audio_key}"},
        MediaFormat=MEDIA_FORMATS[ext],
        OutputBucketName=BUCKET,
        OutputKey=f"transcripts/{recipe_id}.json",
    )
    if len(LANGS) > 1:
        # Hinglish: let Transcribe switch between Hindi and English inside one recording
        params.update(IdentifyMultipleLanguages=True, LanguageOptions=LANGS)
    else:
        params.update(LanguageCode=LANGS[0])
    transcribe().start_transcription_job(**params)
    return job


def wait_for_transcript(job: str, recipe_id: str, timeout: int = 900) -> dict:
    deadline = time.time() + timeout
    while time.time() < deadline:
        status = transcribe().get_transcription_job(TranscriptionJobName=job)["TranscriptionJob"]
        state = status["TranscriptionJobStatus"]
        if state == "COMPLETED":
            obj = s3().get_object(Bucket=BUCKET, Key=f"transcripts/{recipe_id}.json")
            return json.loads(obj["Body"].read())
        if state == "FAILED":
            raise RuntimeError(f"Transcribe failed: {status.get('FailureReason')}")
        time.sleep(4)
    raise TimeoutError("Transcription took too long")


def transcript_to_segments(transcript: dict, max_words: int = 22, gap: float = 1.2) -> list[dict]:
    """Group Transcribe word items into timestamped lines (sentence end, pause, or length)."""
    items = transcript["results"].get("items", [])
    segments, words, start, last_end = [], [], None, None

    def flush():
        nonlocal words, start
        if words:
            segments.append({"start": round(start, 1), "text": " ".join(words).replace(" ,", ",")})
        words, start = [], None

    for it in items:
        content = it["alternatives"][0]["content"]
        if it["type"] == "punctuation":
            if words:
                words[-1] += content
            if content in (".", "?", "!", "।"):
                flush()
            continue
        t0, t1 = float(it["start_time"]), float(it["end_time"])
        if words and last_end is not None and t0 - last_end > gap:
            flush()
        if start is None:
            start = t0
        words.append(content)
        last_end = t1
        if len(words) >= max_words:
            flush()
    flush()
    return segments


def audio_url(audio_key: str) -> str:
    return s3().generate_presigned_url("get_object", Params={"Bucket": BUCKET, "Key": audio_key}, ExpiresIn=3600)


# ---------- recipe store ----------

def save_record(recipe_id: str, record: dict) -> None:
    body = json.dumps(record, ensure_ascii=False, indent=2)
    if BUCKET:
        s3().put_object(Bucket=BUCKET, Key=f"recipes/{recipe_id}.json", Body=body.encode(), ContentType="application/json")
    else:
        LOCAL_DIR.mkdir(parents=True, exist_ok=True)
        (LOCAL_DIR / f"{recipe_id}.json").write_text(body, encoding="utf-8")


def load_record(recipe_id: str) -> dict | None:
    try:
        if BUCKET:
            obj = s3().get_object(Bucket=BUCKET, Key=f"recipes/{recipe_id}.json")
            return json.loads(obj["Body"].read())
        path = LOCAL_DIR / f"{recipe_id}.json"
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
    except Exception:
        return None
