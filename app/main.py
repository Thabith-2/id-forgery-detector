from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse

from app.routes.analyze import router as analyze_router

STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(
    title="ID Forgery Detection",
    description="Upload an ID image (JPEG/PNG) for a heuristic + ML-assisted risk report.",
)

app.include_router(analyze_router, prefix="/api")


@app.get("/")
async def index():
    return FileResponse(STATIC_DIR / "index.html")
