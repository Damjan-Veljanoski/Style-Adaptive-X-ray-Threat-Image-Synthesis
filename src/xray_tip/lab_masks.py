"""Automatic instance masks for the isolated lab scans.

The scans show items inside a thin, nearly transparent bag on a white background.
Metal parts are dark or saturated blue ("strong" pixels). Plastic/wooden handles and
scissor loops are pale orange: they are found with a red-minus-blue "orangeness"
signal ("weak" pixels) and only kept where they connect to a strong core within a
limited distance, so the faint green bag fabric is not picked up.
"""
from __future__ import annotations

import cv2
import numpy as np


def _disk(r: int) -> np.ndarray:
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r))


def strong_mask(img_bgr: np.ndarray, sat_thr: int = 40, gray_thr: int = 200) -> np.ndarray:
    """Dense/metal pixels: saturated or dark."""
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    m = (hsv[..., 1] > sat_thr) | (gray < gray_thr)
    return cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, _disk(5))


def weak_mask(img_bgr: np.ndarray, rb_thr: int = 12) -> np.ndarray:
    """Pale item pixels: pale orange (plastic/wood) or pale blue (thin metal edges).

    Uses |R - B|: the bag fabric is greenish grey with R ~ B, so it stays out.
    """
    img = img_bgr.astype(np.int16)
    m = np.abs(img[..., 2] - img[..., 0]) > rb_thr
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, _disk(3))
    return cv2.morphologyEx(m, cv2.MORPH_CLOSE, _disk(5))


def strong_components(img_bgr: np.ndarray, min_area: int = 150):
    """Connected strong components as (label_image, stats, centroids, kept_ids)."""
    s = strong_mask(img_bgr)
    n, lab, stats, cents = cv2.connectedComponentsWithStats(s, connectivity=8)
    keep = [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] >= min_area]
    return lab, stats, cents, keep


def _fill_specks(m: np.ndarray, max_hole: int = 40) -> np.ndarray:
    """Fill small enclosed holes only (scissor finger holes are much larger)."""
    inv = (1 - m).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(inv, connectivity=4)
    for i in range(1, n):
        if stats[i, cv2.CC_STAT_AREA] < max_hole:
            m[lab == i] = 1
    return m


def grow_instances(img_bgr: np.ndarray, cores: list[np.ndarray], blocked: np.ndarray | None = None,
                   max_dist: int = 70) -> list[np.ndarray]:
    """Grow each strong core into connected weak pixels.

    Weak pixels are given to the nearest core (so touching scissor loops split
    between their own scissors), must lie within `max_dist` px of that core, and
    never enter `blocked` (dilated cores of zipper pulls and excluded items).
    """
    weak = weak_mask(img_bgr)
    if blocked is not None:
        weak = weak & (1 - cv2.dilate(blocked, _disk(7)))
    all_cores = np.zeros(weak.shape, np.uint8)
    for c in cores:
        all_cores |= c
    # Index of the nearest core for every pixel.
    seeds = np.zeros(weak.shape, np.int32)
    for k, c in enumerate(cores, start=1):
        seeds[c > 0] = k
    dist, nearest = cv2.distanceTransformWithLabels((seeds == 0).astype(np.uint8), cv2.DIST_L2, 5,
                                                    labelType=cv2.DIST_LABEL_PIXEL)
    # Map distance-transform labels (one per seed pixel) back to core indices.
    lab_to_core = np.zeros(nearest.max() + 1, np.int32)
    lab_to_core[nearest[seeds > 0]] = seeds[seeds > 0]
    owner = lab_to_core[nearest]

    masks = []
    for k, core in enumerate(cores, start=1):
        allowed = ((weak > 0) & (owner == k) & (dist <= max_dist)) | (core > 0)
        n, lab = cv2.connectedComponents(allowed.astype(np.uint8), connectivity=8)
        ids = np.unique(lab[core > 0])
        m = np.isin(lab, ids[ids > 0]).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, _disk(5)) & ((owner == k) | (core > 0)).astype(np.uint8)
        masks.append(_fill_specks(m))
    return masks


def mask_to_polygons(mask: np.ndarray, epsilon: float = 1.0) -> list[list[list[float]]]:
    """Outer contours as polygons (labelme style). Holes are not represented."""
    contours, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    polys = []
    for c in contours:
        if cv2.contourArea(c) < 30:
            continue
        c = cv2.approxPolyDP(c, epsilon, True)
        if len(c) >= 3:
            polys.append(c.reshape(-1, 2).astype(float).tolist())
    return polys
