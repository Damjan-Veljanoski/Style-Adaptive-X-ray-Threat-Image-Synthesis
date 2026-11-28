"""Portable paths and device selection (L-023).

Paths that end up in tracked or shared files (the pairing files, backgrounds_train.txt, meta.csv of a
synthetic set) are stored relative to the repository root with forward slashes and turned into absolute
paths when read, so the files work on any machine and any operating system. Absolute paths written by
earlier versions are still accepted when read.

Nothing here needs torch at import time: `pick_device` imports it when called.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def to_repo_path(path: str | Path) -> str:
    """How a path is stored in a file: relative to the repository root with forward slashes
    (`pidray/train/xray_00001.png`). A path outside the repository is stored as an absolute path."""
    p = Path(path)
    if not p.is_absolute():
        return p.as_posix()
    try:
        return p.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return str(p)


def from_repo_path(path: str | Path) -> str:
    """The absolute path of a stored path: relative paths are taken from the repository root,
    absolute ones are returned unchanged."""
    p = Path(path)
    return str(p if p.is_absolute() else ROOT / p)


def pick_device(device: str | None = None) -> str:
    """The torch device to compute on: `device` if given, else "cuda" (NVIDIA), "mps" (Apple Silicon)
    or "cpu", in that order of availability."""
    if device:
        return str(device)
    import torch

    if torch.cuda.is_available():
        return "cuda"
    if getattr(torch.backends, "mps", None) is not None and torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def yolo_device(device: str | int | None = None) -> str | int:
    """The same choice in the form Ultralytics expects: 0 (first GPU), "mps" or "cpu"."""
    if device is not None:
        return device
    d = pick_device()
    return 0 if d == "cuda" else d
