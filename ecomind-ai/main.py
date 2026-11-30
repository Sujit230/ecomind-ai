import io
from pathlib import Path

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from PIL import Image
from starlette.requests import Request

from core.advisor import build_advice, build_answer
from core.classifier import classify_from_filename
from core.router import route_question
from core.waste_rules import get_waste_categories, get_waste_info
from executorch_engine.llama_adapter import LlamaExecuTorch

BASE_DIR = Path(__file__).resolve().parent
MAX_UPLOAD_BYTES = 8 * 1024 * 1024
MAX_QUESTION_CHARS = 500
ALLOWED_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}

app = FastAPI(title="EcoMind AI", version="0.1.1")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")
llama = LlamaExecuTorch()


def _error(message: str, status: int) -> JSONResponse:
    return JSONResponse({"error": message}, status_code=status)


def _is_valid_image(content: bytes) -> bool:
    """Check the real file contents, not just the extension."""
    try:
        with Image.open(io.BytesIO(content)) as img:
            if img.format not in ALLOWED_FORMATS:
                return False
            img.verify()
        return True
    except Exception:
        return False


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"request": request, "categories": get_waste_categories()},
    )


@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "app": "EcoMind AI",
        "version": app.version,
        "mode": "starter-demo",
        "llm": llama.status(),
    }


@app.post("/api/analyze")
async def analyze(
    image: UploadFile = File(...),
    category: str = Form(""),
):
    suffix = Path(image.filename or "").suffix.lower()
    if suffix not in ALLOWED_SUFFIXES:
        return _error("Please upload a JPG, PNG, or WEBP image.", 415)

    content = await image.read(MAX_UPLOAD_BYTES + 1)
    if len(content) > MAX_UPLOAD_BYTES:
        return _error("Image is too large. Maximum size is 8 MB.", 413)
    if not _is_valid_image(content):
        return _error("The file is not a valid JPG, PNG, or WEBP image.", 400)

    # The image is checked and then discarded. Nothing is written to disk.
    category = category.strip()
    if category and not get_waste_info(category):
        return _error("Unknown waste category.", 400)

    if category:
        selected, source = category, "Selected by you"
    else:
        selected = classify_from_filename(image.filename or "")
        source = "Guessed from the file name (demo only, not AI vision)"

    info = get_waste_info(selected)
    if not info:
        return {
            "filename": image.filename,
            "classification": "Needs review",
            "source": "No category selected",
            "message": "No image model is connected yet. Select the waste category manually.",
            "advice": None,
        }

    return {
        "filename": image.filename,
        "classification": info["name"],
        "source": source,
        "message": "Starter demo: no image model is connected yet, so please verify the category before acting.",
        "advice": build_advice(selected),
    }


@app.post("/api/ask")
async def ask(question: str = Form(...)):
    question = question.strip()
    if not question:
        return _error("Please type a question.", 400)
    if len(question) > MAX_QUESTION_CHARS:
        return _error(f"Please keep your question under {MAX_QUESTION_CHARS} characters.", 400)

    categories, critical = route_question(question)
    if categories:
        answer = build_answer(categories, critical)
    else:
        answer = (
            "I did not recognise that item. Tell me what it is made of and whether it is "
            "clean, contaminated, or broken. I can help with Plastic, Paper, Glass, Metal, "
            "Organic, E-waste and Hazardous waste. If it is a chemical, medicine, sharp or "
            "battery, do not put it in household waste; ask your local authority. "
            "This starter version uses a local rules database. Llama and ExecuTorch are not connected yet."
        )
    return {"answer": answer}
