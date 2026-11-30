from core.waste_rules import get_waste_categories, get_waste_info

def test_expected_categories_exist():
    categories = get_waste_categories()
    assert "Plastic" in categories
    assert "E-waste" in categories

def test_ewaste_has_safe_disposal_advice():
    info = get_waste_info("E-waste")
    assert "authorised" in info["disposal"].lower()
    assert "batteries" in info["preparation"].lower()


def test_hazardous_category_has_safe_disposal_advice():
    info = get_waste_info("Hazardous")
    assert "drain" in info["disposal"].lower()
    assert "puncture-resistant" in info["preparation"].lower()
