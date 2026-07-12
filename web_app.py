from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path
import uuid
import os

from invoice_pdf import generate_invoice_pdf

app = FastAPI()

BASE_DIR = Path(__file__).resolve().parent
DOWNLOADS_DIR = BASE_DIR / "downloads"
DOWNLOADS_DIR.mkdir(exist_ok=True)

templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "assets")), name="static")


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/generate")
async def generate(request: Request):
    data = await request.json()
    invoice_no = data.get("invoice_no") or f"INV-{uuid.uuid4().hex[:8]}"
    output_path = DOWNLOADS_DIR / f"{invoice_no}.pdf"

    # Ensure keys expected by generate_invoice_pdf exist
    try:
        generate_invoice_pdf(data, output_path, logo_path=str(BASE_DIR / "assets" / "logo.png"), stamp_path=str(BASE_DIR / "assets" / "stamp.png"))
    except Exception as exc:
        return {"error": str(exc)}

    return FileResponse(path=str(output_path), filename=output_path.name, media_type="application/pdf")
