import io

from fastapi.testclient import TestClient
from PIL import Image

import main

client = TestClient(main.app)


def _png() -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (8, 8), "white").save(buf, "PNG")
    return buf.getvalue()


def _post_image(name, data, category=""):
    return client.post(
        "/api/analyze",
        files={"image": (name, data, "image/png")},
        data={"category": category},
    )


def test_health_reports_llm_not_connected():
    body = client.get("/api/health").json()
    assert body["status"] == "ok"
    assert body["llm"]["model_file_found"] is False


def test_home_lists_hazardous_category():
    response = client.get("/")
    assert response.status_code == 200
    assert "Hazardous" in response.text


def test_page_loads_no_external_resources():
    assert "googleapis" not in client.get("/static/style.css").text


def test_battery_question_gets_safety_answer():
    answer = client.post(
        "/api/ask", data={"question": "Can I put a phone battery in the plastic bin?"}
    ).json()["answer"]
    assert answer.startswith("Safety first")
    assert "Category: E-waste" in answer
    assert "\\n" not in answer


def test_empty_and_long_questions_rejected():
    assert client.post("/api/ask", data={"question": "   "}).status_code == 400
    assert client.post("/api/ask", data={"question": "a" * 501}).status_code == 400


def test_fake_image_rejected_with_400():
    response = _post_image("notimage.png", b"this is not an image", "Plastic")
    assert response.status_code == 400
    assert "error" in response.json()


def test_bad_extension_rejected_with_415():
    assert _post_image("notes.txt", b"hi").status_code == 415


def test_oversized_upload_rejected_with_413():
    assert _post_image("big.png", b"0" * (8 * 1024 * 1024 + 1)).status_code == 413


def test_unknown_category_rejected():
    assert _post_image("x.png", _png(), "Banana").status_code == 400


def test_user_selected_category():
    body = _post_image("x.png", _png(), "Plastic").json()
    assert body["classification"] == "Plastic"
    assert body["source"] == "Selected by you"
    assert "\\n" not in body["advice"]


def test_filename_guess_is_labelled_as_not_ai():
    body = _post_image("coke_can.png", _png()).json()
    assert body["classification"] == "Metal"
    assert "not AI" in body["source"]


def test_unrecognised_filename_needs_review():
    body = _post_image("scanner.png", _png()).json()
    assert body["classification"] == "Needs review"


def test_uploads_are_not_stored_or_served():
    _post_image("x.png", _png(), "Plastic")
    assert client.get("/uploads/x.png").status_code == 404
    assert not (main.BASE_DIR / "assets").exists()
