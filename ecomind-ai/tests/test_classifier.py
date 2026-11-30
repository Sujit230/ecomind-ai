import pytest

from core.classifier import classify_from_filename


@pytest.mark.parametrize(
    "name, expected",
    [
        ("coke_can.png", "Metal"),
        ("plastic_bottles.jpg", "Plastic"),
        ("old-phone.webp", "E-waste"),
        ("scanner.png", ""),       # 'can' inside a word must not match
        ("candle_wax.png", ""),
        ("IMG_0001.jpg", ""),
    ],
)
def test_filename_matches_whole_words_only(name, expected):
    assert classify_from_filename(name) == expected
