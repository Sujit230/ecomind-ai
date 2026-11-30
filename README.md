# EcoMind AI: Starter Project (v0.1.1)

A local development prototype for an AI-powered waste sorting and recycling assistant.

## Current functionality
- FastAPI web application, fully offline (fonts are hosted locally)
- Guidance for Plastic, Paper, Glass, Metal, Organic, E-waste and Hazardous waste
- Image upload with real file validation (the image is checked and then discarded, never stored)
- User-confirmed category selection
- Chat-style disposal guide with a whole-word keyword router. Hazardous items such as batteries always get a safety warning first, even if plastic is mentioned
- A separate ExecuTorch integration boundary, reported by `/api/health`

## Important current limitations
This is still Stage 1. It does **not yet perform automatic visual recognition** and it does **not yet load or run Llama through ExecuTorch**. The filename hint is only a demo fallback and is labelled "not AI". Do not present it as a trained image classifier or as Llama inference. Those are planned stages, and they are the hackathon's mandatory requirements.

## What changed in v0.1.1
- Chat: battery questions that mention plastic no longer return Plastic advice; hazardous items take priority and show a safety line
- Added a Hazardous category (sharps, paint and solvents, pesticides, aerosols, medicines)
- Advice text now uses real line breaks (it showed a literal backslash-n before)
- Filename guess matches whole words only ("scanner" no longer counts as "can") and is labelled as a demo guess
- Uploads are validated by content, return proper 400, 413 and 415 errors, and are no longer stored or served publicly
- Google Fonts replaced with local font files so the interface works offline
- `pytest -q` now works (added pytest.ini); 35 tests cover the fixes
- Removed the committed virtual environment, cache files and test image; added .gitignore

## Windows 11 setup (PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation for this terminal session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Run the application:

```powershell
uvicorn main:app --reload
```

Open http://127.0.0.1:8000. Health check: http://127.0.0.1:8000/api/health

## Tests

```powershell
pip install -r requirements-dev.txt
pytest -q
```

## Next implementation stages
1. Add a real waste-image classifier and evaluation dataset.
2. Export and run a Llama-family instruct model with ExecuTorch.
3. Replace the rules-only advisor with the on-device Llama runner, keeping the safety rules and local disposal references.
4. Benchmark on the actual Arm target and document memory, latency and accuracy.
5. Record the demo and finish the technical report.

## Font licences
DM Sans and Manrope are hosted in `static/fonts` under the SIL Open Font License. Licence files are included.

## ExecuTorch references
- https://docs.pytorch.org/executorch/stable/getting-started.html
- https://docs.pytorch.org/executorch/stable/llm/export-llm.html
- https://github.com/pytorch/executorch/tree/main/examples/models/llama
