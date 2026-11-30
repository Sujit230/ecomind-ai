"""Rules-based keyword router for the chat endpoint (Stage 1).

Matches whole words only, so 'scanner' never matches 'can'. Hazardous items
(batteries, sharps, chemicals) are 'critical': they always come first and always
trigger a safety warning, even when another material such as plastic is mentioned.
This is not a language model. Llama through ExecuTorch replaces it in Stage 3.
"""
import re

CRITICAL, STRONG, WEAK = 5, 3, 1

KEYWORDS = {
    "E-waste": {
        "critical": ["battery", "batteries", "power bank", "powerbank", "lithium"],
        "strong": [
            "e-waste", "ewaste", "electronic", "electronics", "phone", "mobile",
            "smartphone", "charger", "cable", "laptop", "computer", "tablet",
            "earphone", "headphone", "television", "tv", "remote control", "adapter",
        ],
        "weak": [],
    },
    "Hazardous": {
        "critical": [
            "syringe", "needle", "sharps", "paint", "thinner", "solvent", "pesticide",
            "insecticide", "aerosol", "spray can", "medicine", "chemical", "bleach", "acid",
        ],
        "strong": [],
        "weak": [],
    },
    "Plastic": {
        "critical": [],
        "strong": ["plastic", "polythene", "polyethylene"],
        "weak": ["bottle", "wrapper", "packet", "container", "cup", "bag", "straw"],
    },
    "Paper": {
        "critical": [],
        "strong": ["paper", "cardboard", "newspaper", "magazine", "carton", "pizza box"],
        "weak": ["box", "book"],
    },
    "Glass": {"critical": [], "strong": ["glass", "jar"], "weak": []},
    "Metal": {
        "critical": [],
        "strong": [
            "metal", "aluminium", "aluminum", "steel", "tin", "tin can",
            "soda can", "drink can", "beer can", "foil",
        ],
        "weak": ["lid"],
    },
    "Organic": {
        "critical": [],
        "strong": [
            "organic", "compost", "food waste", "food scraps", "leftover", "peel",
            "scraps", "vegetable", "fruit", "garden waste", "coffee grounds",
        ],
        "weak": ["food"],
    },
}

ORDER = list(KEYWORDS)


def _hits(words, text):
    count = 0
    for word in words:
        pattern = r"(?<![a-z])" + re.escape(word) + r"(?:s|es)?(?![a-z])"
        if re.search(pattern, text):
            count += 1
    return count


def route_question(question: str, max_categories: int = 3):
    """Return (categories, critical_categories) for a question."""
    text = question.lower()
    scores, critical = {}, set()
    for category, groups in KEYWORDS.items():
        n_critical = _hits(groups["critical"], text)
        total = (
            n_critical * CRITICAL
            + _hits(groups["strong"], text) * STRONG
            + _hits(groups["weak"], text) * WEAK
        )
        if total:
            scores[category] = total
        if n_critical:
            critical.add(category)
    if not scores:
        return [], set()
    ordered = sorted(
        scores, key=lambda c: (c not in critical, -scores[c], ORDER.index(c))
    )
    chosen = [ordered[0]]
    for category in ordered[1:]:
        if len(chosen) >= max_categories:
            break
        if scores[category] >= STRONG or category in critical:
            chosen.append(category)
    return chosen, {c for c in chosen if c in critical}
