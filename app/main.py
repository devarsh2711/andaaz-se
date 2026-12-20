"""Andaaz Se API: upload a home cook's commentary, get back a recipe a first-timer can follow."""
import os
import pathlib
import threading
import uuid

from dotenv import load_dotenv

load_dotenv()  # must run before importing modules that read env vars

from fastapi import FastAPI, File, Form, HTTPException, UploadFile  # noqa: E402
from fastapi.responses import FileResponse, RedirectResponse  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402
from pydantic import BaseModel  # noqa: E402

from . import aws  # noqa: E402
from .agent import transcript_to_recipe  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
app = FastAPI(title="Andaaz Se")
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")

# live progress for jobs running in this process; finished records live in the store
PROGRESS: dict[str, dict] = {}


def _run(recipe_id: str, title: str, cook: str, audio_key: str | None = None, text: str | None = None):
    record = {"id": recipe_id, "title_hint": title, "cook": cook, "audio_key": audio_key}
    try:
        if audio_key and os.getenv("TRANSCRIBER", "aws").lower() == "gemini":
            PROGRESS[recipe_id] = {"status": "transcribing", "message": "Listening to the recording (Gemini)..."}
            from .transcribe_gemini import transcribe
            audio = aws.s3().get_object(Bucket=aws.BUCKET, Key=audio_key)["Body"].read()
            segments = transcribe(audio, audio_key.rsplit(".", 1)[-1])
        elif audio_key:
            PROGRESS[recipe_id] = {"status": "transcribing", "message": "Listening to the recording (Amazon Transcribe)..."}
            job = aws.start_transcription(recipe_id, audio_key)
            transcript = aws.wait_for_transcript(job, recipe_id)
            segments = aws.transcript_to_segments(transcript)
        else:
            segments = [{"start": None, "text": line.strip()} for line in (text or "").splitlines() if line.strip()]
        if not segments:
            raise RuntimeError("No speech found in the recording.")
        record["segments"] = segments
        PROGRESS[recipe_id] = {"status": "writing", "message": "Writing the recipe (Strands agent on Bedrock)..."}
        recipe = transcript_to_recipe(segments, title, cook)
        record["recipe"] = recipe.model_dump()
        record["status"] = "done"
        aws.save_record(recipe_id, record)
        PROGRESS[recipe_id] = {"status": "done"}
    except Exception as exc:  # show the real reason in the UI while developing
        PROGRESS[recipe_id] = {"status": "error", "message": f"{type(exc).__name__}: {exc}"}


@app.get("/")
def index():
    return FileResponse(ROOT / "static" / "index.html")


@app.post("/api/recipes")
async def create_from_audio(audio: UploadFile = File(...), title: str = Form(""), cook: str = Form("")):
    if not aws.BUCKET:
        raise HTTPException(400, "Set S3_BUCKET in .env to upload audio.")
    recipe_id = uuid.uuid4().hex[:10]
    data = await audio.read()
    try:
        key = aws.upload_audio(recipe_id, data, audio.filename or "recording.webm", audio.content_type)
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    PROGRESS[recipe_id] = {"status": "uploaded", "message": "Uploaded to S3"}
    threading.Thread(target=_run, args=(recipe_id, title, cook.strip(), key), daemon=True).start()
    return {"id": recipe_id}


class TextIn(BaseModel):
    transcript: str
    title: str = ""
    cook: str = ""


@app.post("/api/recipes/text")
def create_from_text(body: TextIn):
    """Dev shortcut: skip audio and test the agent on a pasted transcript."""
    recipe_id = uuid.uuid4().hex[:10]
    PROGRESS[recipe_id] = {"status": "writing", "message": "Writing the recipe..."}
    threading.Thread(target=_run, args=(recipe_id, body.title, body.cook.strip(), None, body.transcript), daemon=True).start()
    return {"id": recipe_id}


@app.get("/api/recipes/{recipe_id}")
def get_recipe(recipe_id: str):
    progress = PROGRESS.get(recipe_id)
    if progress and progress["status"] not in ("done",):
        return progress
    record = aws.load_record(recipe_id)
    if not record:
        raise HTTPException(404, "Recipe not found")
    return {"status": "done", "id": recipe_id, "recipe": record["recipe"],
            "cook": record.get("cook") or "", "has_audio": bool(record.get("audio_key")), "segments": record.get("segments", [])}


class AnswerIn(BaseModel):
    step_number: int
    answer: str


@app.post("/api/recipes/{recipe_id}/answers")
def save_answer(recipe_id: str, body: AnswerIn):
    record = aws.load_record(recipe_id)
    if not record:
        raise HTTPException(404, "Recipe not found")
    for step in record["recipe"]["steps"]:
        if step["number"] == body.step_number:
            step["dadi_answer"] = body.answer.strip() or None
            aws.save_record(recipe_id, record)
            return {"ok": True}
    raise HTTPException(404, "Step not found")


@app.get("/api/recipes/{recipe_id}/audio")
def get_audio(recipe_id: str):
    record = aws.load_record(recipe_id)
    if not record or not record.get("audio_key"):
        raise HTTPException(404, "No audio for this recipe")
    return RedirectResponse(aws.audio_url(record["audio_key"]))
