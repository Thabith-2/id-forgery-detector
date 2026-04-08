from fastapi import APIRouter, File, HTTPException, UploadFile
from PIL import Image

from app.services.ml_signals import patch_anomaly_signal
from app.services.report import generate_report
from app.services.scoring import calculate_score
from app.services.validation import validate_image

router = APIRouter(tags=["analyze"])


def _run_image_checks(image) -> dict:
    """Heuristic checks plus ML-based patch consistency (IsolationForest)."""
    gray = image.convert("L")
    w, h = gray.size
    max_side = 512
    if max(w, h) > max_side:
        scale = max_side / max(w, h)
        gray = gray.resize(
            (max(1, int(w * scale)), max(1, int(h * scale))),
            resample=Image.LANCZOS,
        )
    pixels = list(gray.getdata())
    n = len(pixels)
    mean = sum(pixels) / n
    var = sum((p - mean) ** 2 for p in pixels) / n

    brightness_issue = mean < 40 or mean > 215
    noise_anomaly = var > 2200
    text_contrast_sufficient = var > 80

    arr = gray.load()
    w, h = gray.size
    diffs = []
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            diffs.append(
                abs(arr[x, y] - arr[x - 1, y]) + abs(arr[x, y] - arr[x, y - 1])
            )
    edge_strength = sum(diffs) / len(diffs) if diffs else 0.0
    edge_anomaly = edge_strength > 25

    ml = patch_anomaly_signal(image)

    return {
        "edge_anomaly": edge_anomaly,
        "noise_anomaly": noise_anomaly,
        "text_contrast_sufficient": text_contrast_sufficient,
        "brightness_issue": brightness_issue,
        "patch_region_anomaly": ml["patch_region_anomaly"],
        "patch_outlier_fraction": ml["patch_outlier_fraction"],
    }


@router.post("/analyze")
async def analyze(file: UploadFile = File(...)):
    try:
        image = await validate_image(file)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e

    results = _run_image_checks(image)
    score = calculate_score(results)
    return generate_report(score, results)
