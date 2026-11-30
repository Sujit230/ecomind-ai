import pytest

from core.advisor import build_advice, build_answer
from core.router import route_question


@pytest.mark.parametrize(
    "question, first, critical",
    [
        ("How do I dispose of an old phone?", "E-waste", False),
        ("Can I put a phone battery in the plastic bin?", "E-waste", True),
        ("Where do I throw a battery inside a plastic case?", "E-waste", True),
        ("Old batteries", "E-waste", True),
        ("Plastic bottle", "Plastic", False),
        ("Food scraps", "Organic", False),
        ("Can I recycle a pizza box?", "Paper", False),
        ("How do I dispose of a used syringe or paint thinner?", "Hazardous", True),
    ],
)
def test_routing_and_safety(question, first, critical):
    categories, crit = route_question(question)
    assert categories[0] == first
    assert bool(crit) is critical


def test_battery_beats_plastic_even_when_plastic_is_named():
    categories, critical = route_question("Can I put a phone battery in the plastic bin?")
    assert categories[0] == "E-waste"
    assert "Plastic" in categories
    assert critical == {"E-waste"}


def test_mixed_material_returns_both():
    categories, _ = route_question("What about a glass jar with a metal lid?")
    assert categories[:2] == ["Glass", "Metal"]


def test_unknown_and_modal_can_do_not_match():
    assert route_question("hello")[0] == []
    # the word 'can' as a verb must not route to Metal
    assert route_question("Can I recycle this?")[0] == []


def test_advice_uses_real_newlines():
    for text in (build_advice("Plastic"), build_answer(["E-waste"], {"E-waste"})):
        assert "\\n" not in text
        assert "\n" in text


def test_critical_answer_starts_with_safety_line():
    assert build_answer(["E-waste", "Plastic"], {"E-waste"}).startswith("Safety first")
