"""Data shapes for a recipe. The agent fills these in; the page reads them."""
from typing import Optional

from pydantic import BaseModel, Field


class Ingredient(BaseModel):
    name: str = Field(description="Ingredient in simple English, e.g. 'red carrots, grated'")
    amount: str = Field(description="Best amount for a first-timer, e.g. 'about 1 cup (250 ml)'. Use 'to taste' only if nothing better is possible.")
    dadi_said: Optional[str] = Field(default=None, description="The cook's exact words for the amount, in the original language/script, e.g. 'ek katori'")
    is_estimate: bool = Field(description="True if the amount was converted from a vague measure or guessed")


class Step(BaseModel):
    number: int
    instruction: str = Field(description="One clear action in simple English that a first-timer can follow")
    cue: Optional[str] = Field(default=None, description="The sense-based sign that tells you the step is done (colour, smell, sound, texture), in English")
    dadi_said: str = Field(description="The cook's original words for this step, copied from the transcript in its original language/script")
    start_seconds: Optional[float] = Field(default=None, description="Timestamp in seconds of the transcript line where this step starts; null if no timestamps")
    ask_dadi: Optional[str] = Field(default=None, description="A short, specific question to ask the cook when the audio cannot settle something (a gesture, 'itna', 'aise', 'jab tak theek lage'). Null if the step is clear.")
    dadi_answer: Optional[str] = Field(default=None, description="Always null when generating; filled in later with the cook's answer")


class Recipe(BaseModel):
    title: str
    serves: Optional[str] = None
    total_time: Optional[str] = None
    ingredients: list[Ingredient]
    steps: list[Step]
    tips: list[str] = Field(default_factory=list, description="The cook's extra advice and warnings, in English")
