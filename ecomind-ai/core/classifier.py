"""Temporary demo classifier. Replace with a trained waste-image model in Stage 2.

It only looks at whole words in the file name. It is not computer vision.
"""
import re
from pathlib import Path

MAPPING = {
    "plastic": "Plastic",
    "bottle": "Plastic",
    "paper": "Paper",
    "cardboard": "Paper",
    "glass": "Glass",
    "jar": "Glass",
    "metal": "Metal",
    "can": "Metal",
    "food": "Organic",
    "peel": "Organic",
    "battery": "E-waste",
    "batteries": "E-waste",
    "phone": "E-waste",
    "charger": "E-waste",
    "laptop": "E-waste",
    "syringe": "Hazardous",
    "needle": "Hazardous",
    "paint": "Hazardous",
}


def _forms(token: str):
    yield token
    if token.endswith("es"):
        yield token[:-2]
    if token.endswith("s"):
        yield token[:-1]


def classify_from_filename(filename: str) -> str:
    stem = Path(filename or "").stem.lower()
    for token in re.findall(r"[a-z]+", stem):
        for form in _forms(token):
            if form in MAPPING:
                return MAPPING[form]
    return ""
