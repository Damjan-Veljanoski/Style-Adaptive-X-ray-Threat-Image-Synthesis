"""Item-region statistics shared by the quality checks and analyses (L-017).

Used by notebook 03 (calibration fit), 04 (colour check of the fusion networks), 06 (synthesis quality,
gates G1-G3, fusion metrics) and 08 (real item statistics per split).
"""
from __future__ import annotations

import cv2
import numpy as np

# Our class names (D-002) -> PIDray category names in the COCO annotation files.
PIDRAY_NAMES = {"knife": "Knife", "wrench": "Wrench", "scissors": "Scissors"}


def polygon_mask(shape: tuple[int, ...], segmentation: list) -> np.ndarray:
    """uint8 0/1 mask of a PIDray instance: every polygon of its COCO `segmentation` filled."""
    m = np.zeros(shape[:2], np.uint8)
    for poly in segmentation:
        cv2.fillPoly(m, [np.round(np.array(poly).reshape(-1, 2)).astype(np.int32)], 1)
    return m


def hsv_stats(px: np.ndarray) -> dict:
    """Mean saturation and value and the bright / dark shares of an (N, 3) HSV pixel array."""
    px = px.astype(np.float32)
    return {"S": px[:, 1].mean(), "V": px[:, 2].mean(), "dark": (px[:, 2] < 40).mean(),
            "bright": (px[:, 2] > 200).mean()}


def hf_energy(img: np.ndarray, m: np.ndarray) -> float:
    """Mean |grey - Gaussian blur (sigma 1)| in the mask interior (eroded 5x5, so the outline is excluded).
    Dither and stripe patterns raise it; a smooth item lowers it."""
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    lap = np.abs(g - cv2.GaussianBlur(g, (0, 0), 1.0))
    inner = cv2.erode(m.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    return float(lap[inner].mean()) if inner.sum() > 20 else np.nan
