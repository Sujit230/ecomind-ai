from core.waste_rules import get_waste_info

FOOTER = "Local rules vary. Check your municipal waste authority's instructions."
SAFETY = (
    "Safety first: batteries, electronics and hazardous items must never go in "
    "ordinary recycling or household bins, even when they are inside or attached "
    "to another material."
)


def _block(info: dict) -> str:
    return "\n".join(
        [
            f"Category: {info['name']}",
            f"Examples: {info['examples']}",
            f"Preparation: {info['preparation']}",
            f"Disposal: {info['disposal']}",
            f"Recycling: {info['recycling']}",
            f"Environmental impact: {info['impact']}",
        ]
    )


def build_advice(category: str) -> str:
    info = get_waste_info(category)
    if not info:
        return "I could not identify that category. Please provide more details."
    return _block(info) + "\n" + FOOTER


def build_answer(categories, critical=None) -> str:
    """Answer for one or more categories. Critical (hazardous) items get a safety line first."""
    parts = []
    if critical:
        parts.append(SAFETY)
    for category in categories:
        info = get_waste_info(category)
        if info:
            parts.append(_block(info))
    if not parts:
        return "I could not identify that category. Please provide more details."
    parts.append(FOOTER)
    return "\n\n".join(parts)
