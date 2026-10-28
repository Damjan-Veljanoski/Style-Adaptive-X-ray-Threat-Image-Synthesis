"""Contact sheet of synthetic images with their YOLO boxes drawn, for visual checks.

Usage: python scripts/preview_synthetic.py data/synth/multiplicative [n] [out.jpg]
"""
import sys
from pathlib import Path

import cv2
import numpy as np

CLASSES = ["knife", "wrench", "scissors"]
COLORS = [(0, 0, 230), (230, 120, 0), (0, 160, 0)]
d = Path(sys.argv[1])
n = int(sys.argv[2]) if len(sys.argv) > 2 else 20
out = Path(sys.argv[3]) if len(sys.argv) > 3 else d / "preview.jpg"
tiles = []
for ip in sorted((d / "images").glob("*.png"))[:n]:
    img = cv2.imread(str(ip))
    H, W = img.shape[:2]
    for line in (d / "labels" / f"{ip.stem}.txt").read_text().splitlines():
        c, cx, cy, w, h = line.split()
        c, cx, cy, w, h = int(c), float(cx) * W, float(cy) * H, float(w) * W, float(h) * H
        p0, p1 = (int(cx - w / 2), int(cy - h / 2)), (int(cx + w / 2), int(cy + h / 2))
        cv2.rectangle(img, p0, p1, COLORS[c], 2)
        cv2.putText(img, CLASSES[c], (p0[0], max(p0[1] - 4, 12)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, COLORS[c], 2)
    s = min(360 / W, 300 / H)
    img = cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    t = np.full((310, 360, 3), 255, np.uint8)
    t[:img.shape[0], :img.shape[1]] = img
    cv2.putText(t, ip.stem, (3, 306), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1)
    tiles.append(t)
cols = 5
tiles += [np.full_like(tiles[0], 255)] * (-len(tiles) % cols)
cv2.imwrite(str(out), np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]),
            [cv2.IMWRITE_JPEG_QUALITY, 90])
print(out)
