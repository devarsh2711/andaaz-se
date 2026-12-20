"""Strands agent that turns a home cook's timestamped commentary into a Recipe."""
import os

from strands import Agent, tool
from strands.models import BedrockModel

from . import kitchen
from .models import Recipe

SYSTEM_PROMPT = """You turn a home cook's spoken cooking commentary (Hindi, English or Hinglish,
transcribed by speech recognition) into a recipe a first-time cook can follow. Home cooks
like this cook "andaaz se": by eye, feel and habit, not by measuring cups.

Rules:
1. Use only what the cook says. Never add ingredients, steps or amounts they did not mention.
   The transcript may have speech-recognition errors; fix obvious ones from context.
2. For EVERY vague or home measure (chutki, chammach, katori, mutthi, thoda sa, itna,
   andaaz se, a glass, ...) call the kitchen_measure tool, always passing the ingredient.
   Put the tool's estimate into `amount` as it is. Do not convert it into other units
   or replace it with your own guess. Look up all the measures together in one turn
   (several kitchen_measure calls at once), not one per turn.
   Keep the cook's own words in `dadi_said` and set `is_estimate` to true.
3. Each step: one clear action in simple English. Copy the cook's original words for that
   step into `dadi_said` (original script, do not translate), and set `start_seconds` to the
   timestamp of the line where the step begins.
4. Keep the sensory cues they give (colour, smell, sound, texture, "jab tak ubaal na aaye")
   in `cue`. These matter more than exact times.
5. When the audio cannot settle something, because the cook points or shows ("itna", "aise",
   "yeh wala", "dekho"), or the tool says ask_dadi, or the amount depends on taste,
   write ONE short, specific question to the cook in `ask_dadi`, e.g.
   "How much ginger did you add here: a 1-inch piece or more?". Leave it null when the step is clear.
6. Their advice and warnings go in `tips`.
"""


@tool
def kitchen_measure(phrase: str, ingredient: str = "") -> dict:
    """Convert a vague Indian home-kitchen measure into a standard estimate.

    Args:
        phrase: The cook's words for the amount, e.g. "ek katori", "chutki bhar", "thoda sa".
        ingredient: What it is an amount of, e.g. "sugar".
    """
    return kitchen.lookup(phrase, ingredient)


def _model():
    # Bedrock by default. MODEL_PROVIDER=gemini is a fallback I added while my
    # new AWS account was stuck in verification and Bedrock calls were blocked.
    if os.getenv("MODEL_PROVIDER", "bedrock").lower() == "gemini":
        from strands.models.gemini import GeminiModel  # needs: pip install google-genai
        return GeminiModel(
            client_args={"api_key": os.environ["GEMINI_API_KEY"]},
            model_id=os.getenv("GEMINI_MODEL_ID", "gemini-flash-latest"),
            params={"temperature": 0.2},
        )
    kwargs = {"temperature": 0.2}
    if os.getenv("BEDROCK_MODEL_ID"):
        kwargs["model_id"] = os.environ["BEDROCK_MODEL_ID"]
    return BedrockModel(region_name=os.getenv("BEDROCK_REGION") or os.getenv("AWS_REGION"), **kwargs)


def transcript_to_recipe(segments: list[dict], title_hint: str = "", cook: str = "") -> Recipe:
    """segments: [{"start": float|None, "text": str}, ...]"""
    lines = []
    for s in segments:
        stamp = f"[{s['start']:.1f}s] " if s.get("start") is not None else ""
        lines.append(stamp + s["text"])
    prompt = (
        (f"The dish: {title_hint}\n" if title_hint else "")
        + (f"The cook is called: {cook}\n" if cook else "")
        + "\nTranscript of the cook's commentary:\n\n"
        + "\n".join(lines)
    )
    agent = Agent(
        model=_model(),
        system_prompt=SYSTEM_PROMPT,
        tools=[kitchen_measure],
        callback_handler=None,
    )
    result = agent(prompt, structured_output_model=Recipe)
    return result.structured_output
