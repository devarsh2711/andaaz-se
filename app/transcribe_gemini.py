"""Speech to timestamped lines with Gemini.

Used when TRANSCRIBER=gemini. My AWS account is on the free plan, where
Amazon Transcribe isn't available, so this does the same job: audio in,
[{"start": seconds, "text": line}, ...] out, same shape as aws.transcript_to_segments.
"""
import json
import os

from google import genai
from google.genai import types
from pydantic import BaseModel

# Gemini lists WebM and MP4 under video types; audio-only files in those containers work fine.
MIME = {"mp3": "audio/mp3", "wav": "audio/wav", "ogg": "audio/ogg", "flac": "audio/flac",
        "webm": "video/webm", "weba": "video/webm", "m4a": "video/mp4", "mp4": "video/mp4"}

PROMPT = """Transcribe this recording of someone explaining how to cook something.
They speak Hindi, English or a mix (Hinglish). Write Hindi words in Roman script
(e.g. "adrak ka itna bada tukda"), exactly as said. Don't translate, summarise or fix grammar.
Split it into short lines, one per sentence or pause, and give the time each line starts
as MM:SS from the beginning of the recording."""


class Line(BaseModel):
    start: str  # "MM:SS"
    text: str


def _seconds(stamp: str) -> float | None:
    try:
        parts = [float(p) for p in stamp.strip().split(":")]
    except ValueError:
        return None
    total = 0.0
    for p in parts:
        total = total * 60 + p
    return round(total, 1)


def transcribe(audio: bytes, ext: str) -> list[dict]:
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    resp = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL_ID", "gemini-flash-latest"),
        contents=[types.Part.from_bytes(data=audio, mime_type=MIME.get(ext, "audio/ogg")), PROMPT],
        config=types.GenerateContentConfig(
            temperature=0,
            response_mime_type="application/json",
            response_schema=list[Line],
        ),
    )
    lines = json.loads(resp.text)
    return [{"start": _seconds(l["start"]), "text": l["text"].strip()} for l in lines if l.get("text", "").strip()]
