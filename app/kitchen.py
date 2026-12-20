"""Rough standard amounts for common home measures (katori, chammach, chutki, ...).

The agent calls lookup() through the kitchen_measure tool so the same word
always maps to the same estimate.
"""

# phrase (lower-case, romanised or Devanagari) -> (estimate, confidence, note)
MEASURES = {
    "chutki": ("a pinch (about 1/8 tsp)", "high", None),
    "चुटकी": ("a pinch (about 1/8 tsp)", "high", None),
    "chhota chammach": ("1 tsp", "high", None),
    "chota chammach": ("1 tsp", "high", None),
    "छोटा चम्मच": ("1 tsp", "high", None),
    "bada chammach": ("1 tbsp", "high", None),
    "बड़ा चम्मच": ("1 tbsp", "high", None),
    "chammach": ("about 1 tbsp", "medium", "Home spoons vary; ask which spoon the cook uses."),
    "चम्मच": ("about 1 tbsp", "medium", "Home spoons vary; ask which spoon the cook uses."),
    "katori": ("about 150 ml (2/3 cup)", "medium", "Katoris range from 120 to 200 ml."),
    "कटोरी": ("about 150 ml (2/3 cup)", "medium", "Katoris range from 120 to 200 ml."),
    "glass": ("about 250 ml (1 cup)", "medium", None),
    "गिलास": ("about 250 ml (1 cup)", "medium", None),
    "mutthi": ("about 1/4 cup (a fistful)", "medium", None),
    "mutthi bhar": ("about 1/4 cup (a fistful)", "medium", None),
    "मुट्ठी": ("about 1/4 cup (a fistful)", "medium", None),
    "paav": ("250 g", "high", None),
    "पाव": ("250 g", "high", None),
    "aadha kilo": ("500 g", "high", None),
    "आधा किलो": ("500 g", "high", None),
    "kilo": ("1 kg", "high", None),
    "किलो": ("1 kg", "high", None),
    "thoda sa": ("a small amount", "low", "Depends on the ingredient: ~1/2 tsp for spices, ~2 tbsp for ghee or liquids. Ask the cook."),
    "thoda": ("a small amount", "low", "Depends on the ingredient: ~1/2 tsp for spices, ~2 tbsp for ghee or liquids. Ask the cook."),
    "थोड़ा": ("a small amount", "low", "Depends on the ingredient: ~1/2 tsp for spices, ~2 tbsp for ghee or liquids. Ask the cook."),
    "itna": ("unknown, shown by hand", "none", "The cook is pointing or showing; the microphone cannot capture it. Ask the cook."),
    "इतना": ("unknown, shown by hand", "none", "The cook is pointing or showing; the microphone cannot capture it. Ask the cook."),
    "andaaz se": ("to taste", "none", "Start small, taste, and add more. Ask the cook for a starting amount."),
    "अंदाज़ से": ("to taste", "none", "Start small, taste, and add more. Ask the cook for a starting amount."),
    "swaad anusaar": ("to taste", "none", "Start small, taste, and add more."),
    "स्वाद अनुसार": ("to taste", "none", "Start small, taste, and add more."),
}


# A plain "chammach" of tea leaves, sugar or masala is a regular teaspoon at home,
# but a "chammach" of ghee, oil or atta is closer to a tablespoon.
SMALL_SPOON_INGREDIENTS = (
    "tea", "patti", "chai", "sugar", "cheeni", "salt", "namak", "masala", "elaichi",
    "cardamom", "haldi", "turmeric", "mirch", "chilli", "pepper", "jeera", "cumin",
    "coffee", "ajwain", "saunf", "rai", "dhaniya", "coriander",
)


def lookup(phrase: str, ingredient: str = "") -> dict:
    """Return the best standard estimate for a vague home measure."""
    p = phrase.strip().lower()
    ing = ingredient.lower()
    # longest matching key wins, so "chhota chammach" beats "chammach"
    for key in sorted(MEASURES, key=len, reverse=True):
        if key in p:
            estimate, confidence, note = MEASURES[key]
            if key in ("chammach", "चम्मच") and any(w in ing for w in SMALL_SPOON_INGREDIENTS):
                estimate, note = "about 1 tsp (a regular kitchen spoon)", None
            # multiplier words like "do" (2), "aadha" (half)
            mult = ""
            for word, label in (("aadha", "half of "), ("आधा", "half of "), ("do ", "2 x "), ("दो ", "2 x "), ("teen ", "3 x "), ("तीन ", "3 x ")):
                if p.startswith(word) and key not in ("aadha kilo", "आधा किलो"):
                    mult = label
            return {
                "phrase": phrase,
                "ingredient": ingredient,
                "estimate": mult + estimate,
                "confidence": confidence,
                "ask_dadi": confidence in ("low", "none"),
                "note": note,
            }
    return {
        "phrase": phrase,
        "ingredient": ingredient,
        "estimate": None,
        "confidence": "none",
        "ask_dadi": True,
        "note": "Unknown measure; keep the cook's words and ask them.",
    }
