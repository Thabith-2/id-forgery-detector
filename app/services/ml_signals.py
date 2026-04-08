"""Unsupervised patch-level anomaly: IsolationForest (sklearn) with NumPy fallback."""

from __future__ import annotations

import numpy as np
from PIL import Image

try:
    from sklearn.ensemble import IsolationForest

    _SKLEARN_AVAILABLE = True
except ImportError:
    IsolationForest = None  # type: ignore[misc, assignment]
    _SKLEARN_AVAILABLE = False


def _patch_feature_matrix(gray: np.ndarray, grid: tuple[int, int] = (4, 4)) -> np.ndarray:
    h, w = gray.shape
    gh, gw = grid
    cell_h = max(1, h // gh)
    cell_w = max(1, w // gw)
    rows = []
    for i in range(gh):
        for j in range(gw):
            patch = gray[i * cell_h : (i + 1) * cell_h, j * cell_w : (j + 1) * cell_w]
            if patch.size == 0:
                continue
            p = patch.astype(np.float64)
            gy, gx = np.gradient(p)
            edge = float(np.mean(np.abs(gx)) + np.mean(np.abs(gy)))
            rows.append([float(p.mean()), float(p.std()), edge])
    return np.array(rows, dtype=np.float64)


def _outlier_fraction_sklearn(X: np.ndarray) -> float:
    n = X.shape[0]
    contamination = min(0.2, max(0.08, 2.0 / n))
    model = IsolationForest(
        random_state=42,
        contamination=contamination,
        n_estimators=80,
    )
    model.fit(X)
    pred = model.predict(X)
    return float(np.mean(pred == -1))


def _outlier_fraction_numpy(X: np.ndarray) -> float:
    """Robust multivariate distance from patch medians (no sklearn)."""
    med = np.median(X, axis=0)
    mad = np.median(np.abs(X - med), axis=0)
    mad = np.where(mad < 1e-6, 1.0, mad)
    z = np.abs((X - med) / mad)
    patch_scores = np.mean(z, axis=1)
    thresh = np.percentile(patch_scores, 100 * (1 - min(0.2, max(0.08, 2.0 / len(patch_scores)))))
    return float(np.mean(patch_scores >= thresh))


def patch_anomaly_signal(image: Image.Image) -> dict:
    """
    Treats each grid cell as a sample in feature space (mean, std, edge energy).
    Uses IsolationForest when scikit-learn is installed; otherwise a robust NumPy heuristic.
    """
    gray = np.array(image.convert("L"))
    h, w = gray.shape
    max_side = 256
    if max(h, w) > max_side:
        scale = max_side / max(h, w)
        pil = Image.fromarray(gray).resize(
            (max(1, int(w * scale)), max(1, int(h * scale))),
            resample=Image.LANCZOS,
        )
        gray = np.array(pil)

    X = _patch_feature_matrix(gray, grid=(4, 4))
    n = X.shape[0]
    if n < 6:
        return {"patch_region_anomaly": False, "patch_outlier_fraction": 0.0}

    if _SKLEARN_AVAILABLE:
        outlier_frac = _outlier_fraction_sklearn(X)
    else:
        outlier_frac = _outlier_fraction_numpy(X)

    patch_region_anomaly = outlier_frac >= 0.1875

    return {
        "patch_region_anomaly": patch_region_anomaly,
        "patch_outlier_fraction": round(outlier_frac, 3),
    }
