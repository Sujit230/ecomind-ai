import json
from functools import lru_cache
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "waste_categories.json"


@lru_cache(maxsize=1)
def _load():
    with DATA_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)


def get_waste_categories():
    return list(_load().keys())


def get_waste_info(category: str):
    return _load().get(category)
