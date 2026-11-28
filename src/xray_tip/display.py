"""Small display helpers shared by the notebooks: images are shown downscaled so the saved notebooks
stay small, and paths are printed relative to the repository root."""
from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np

from xray_tip.paths import ROOT, to_repo_path


def rgb(img: np.ndarray) -> np.ndarray:
    """BGR (OpenCV) or grey image -> RGB for matplotlib."""
    if img.ndim == 2:
        return img
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


def shrink(img: np.ndarray, max_side: int = 900) -> np.ndarray:
    """Downscale so the longer side is at most `max_side` pixels (never upscales)."""
    s = max_side / max(img.shape[:2])
    return cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) if s < 1 else img


def show(images, titles=None, cols: int | None = None, width: float = 14, height: float | None = None,
         cmap: str | None = None, suptitle: str | None = None):
    """Show one or more BGR / grey images side by side (BGR is converted, axes hidden)."""
    import matplotlib.pyplot as plt

    if isinstance(images, np.ndarray):
        images = [images]
    images = list(images)
    titles = list(titles) if titles is not None else [None] * len(images)
    cols = cols or min(len(images), 4)
    rows = -(-len(images) // cols)
    h0, w0 = images[0].shape[:2]
    height = height or width / cols * h0 / w0 * rows + 0.4 * rows
    fig, axes = plt.subplots(rows, cols, figsize=(width, height), squeeze=False)
    for ax in axes.flat:
        ax.axis("off")
    for ax, im, t in zip(axes.flat, images, titles):
        ax.imshow(rgb(shrink(im)), cmap=cmap or ("gray" if im.ndim == 2 else None))
        if t:
            ax.set_title(t, fontsize=9)
    if suptitle:
        fig.suptitle(suptitle)
    fig.tight_layout()
    plt.show()


def show_file(path: str | Path, width: float = 14, max_side: int = 1600) -> None:
    """Show a saved figure (PNG or JPEG) downscaled, with its repo-relative path as the title."""
    p = Path(path)
    p = p if p.is_absolute() else ROOT / p
    if not p.exists():
        print(f"not found: {to_repo_path(p)}")
        return
    img = shrink(cv2.imread(str(p)), max_side)
    show(img, [to_repo_path(p)], cols=1, width=width)


def show_markdown(path: str | Path, max_lines: int | None = None) -> None:
    """Render a saved Markdown result file in the notebook."""
    from IPython.display import Markdown, display

    p = Path(path)
    p = p if p.is_absolute() else ROOT / p
    if not p.exists():
        print(f"not found: {to_repo_path(p)}")
        return
    lines = p.read_text(encoding="utf-8").splitlines()
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines] + [f"\n*... {len(lines) - max_lines} more lines in `{to_repo_path(p)}`*"]
    display(Markdown("\n".join(lines)))


def tile(images, cols: int, size: tuple[int, int] = (240, 240), labels=None) -> np.ndarray:
    """Tile BGR images into one sheet, each fitted into `size` (width, height) on white."""
    W, H = size
    tiles = []
    for k, im in enumerate(images):
        s = min(W / im.shape[1], H / im.shape[0])
        im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
        if im.ndim == 2:
            im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
        t = np.full((H + (18 if labels else 0), W, 3), 255, np.uint8)
        t[:im.shape[0], :im.shape[1]] = im
        if labels:
            cv2.putText(t, str(labels[k])[:40], (3, H + 13), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 1)
        tiles.append(t)
    tiles += [np.full_like(tiles[0], 255)] * (-len(tiles) % cols)
    return np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)])
