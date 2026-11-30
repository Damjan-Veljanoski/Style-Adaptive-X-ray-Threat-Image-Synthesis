"""Desktop demo: pick a blending method, a bag and a lab-scanned threat item, press Go, see the result.

Run from the repository folder:

    uv run python app.py                # automatic device (cuda, else mps, else cpu)
    uv run python app.py --device cpu   # force the CPU

It needs pidray/ and the generator weights in runs/rwsc/ (both from the Google Drive download) and
data/pidray_yolo/ (built by notebook 02). Methods whose weights are missing are left out of the list.
The rendering is the same code as notebook 09 (xray_tip.synthesis and xray_tip.rwsc).
"""
from __future__ import annotations

import argparse
import os
import random
import sys
import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)

import cv2  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from PIL import Image, ImageTk  # noqa: E402

from xray_tip import synthesis as S  # noqa: E402
from xray_tip.paths import ROOT as LIB_ROOT, pick_device, to_repo_path  # noqa: E402

REAL = Path("data/pidray_yolo")
SIZE_CACHE = Path("outputs/app/real_sizes.npz")
SAVE_DIR = Path("outputs/app")
DOWNLOAD_HINT = "see the README section 'Download the data and trained models'"
ZOOM = (0.4, 1.5)    # zoom limits of the synthesis protocol (configs/synthesis.yaml)
MIN_INSIDE = 0.9     # share of the item that must lie on the bag region

# label shown in the list: (technique, blend method, calibrated item, generator weights)
METHODS = [
    ("RWSC-Fusion v3  (C3, final model)", "rwsc_v3", "rwsc", True, "runs/rwsc/rwsc_v3/weights/last.pt"),
    ("Concatenation ablation v3  (D3)", "concat_v3", "concat", True, "runs/rwsc/concat_v3/weights/last.pt"),
    ("Multiplicative TIP  (B)", "multiplicative", "multiplicative", False, None),
    ("Calibrated multiplicative  (B+)", "multiplicative_cal", "multiplicative", True, None),
    ("Noise-matched calibrated multiplicative  (F)", "multiplicative_noise", "multiplicative_noise", True, None),
    ("RWSC-Fusion v2, first version  (C v2)", "rwsc_v2", "rwsc", False, "runs/rwsc/rwsc/weights/last.pt"),
    ("Concatenation v2, first version  (D v2)", "concat_v2", "concat", False, "runs/rwsc/concat/weights/last.pt"),
    ("Plain paste  (alpha, baseline for figures)", "alpha", "alpha", False, None),
]
ALL_LABEL = "Compare all methods side by side"
DETECTORS = [  # label: run directory under runs/detect/ (seed 0 of each condition)
    ("none", None),
    ("A: real images only", "expA_real_only"),
    ("B: + multiplicative TIP", "expB_multiplicative"),
    ("B+: + calibrated multiplicative", "expBp_multcal"),
    ("C3: + RWSC-Fusion v3", "expC_rwsc_v3"),
    ("D3: + concatenation v3", "expD_concat_v3"),
]


# ----------------------------------------------------------------------------- rendering (no GUI)

class Engine:
    """Everything that turns (method, item, bag, geometry) into an image. Shared with notebook 09."""

    def __init__(self, device: str | None):
        self.device = pick_device(device)
        self.items = S.load_items()
        self.items_by_id = {i.instance_id: i for i in self.items}
        self.pool = S.background_pool(REAL)
        self.pool_by_name = {Path(p).name: p for p in self.pool}
        self.calibration = S.load_calibration("configs/calibration.yaml")
        self.methods = [m for m in METHODS if not m[4] or Path(m[4]).exists()]
        self.missing = [m[1] for m in METHODS if m not in self.methods]
        self.detectors = [d for d in DETECTORS if d[1] is None or self._det_weights(d[1]).exists()]
        self.sizes: dict[str, np.ndarray] | None = None
        self._fusers: dict[str, object] = {}
        self._dets: dict[str, object] = {}
        self._lock = threading.Lock()

    @staticmethod
    def _det_weights(run: str) -> Path:
        return Path("runs/detect") / run / "weights" / "best.pt"

    def load_sizes(self) -> None:
        """Long sides of the real PIDray training boxes per class (cached: the first computation takes ~30 s)."""
        if SIZE_CACHE.exists():
            z = np.load(SIZE_CACHE)
            self.sizes = {c: z[c] for c in S.CLASSES}
            return
        sizes = S.real_long_sides(REAL / "labels" / "train", REAL / "images" / "train")
        SIZE_CACHE.parent.mkdir(parents=True, exist_ok=True)
        np.savez(SIZE_CACHE, **sizes)
        self.sizes = sizes

    def fuser(self, weights: str):
        if weights not in self._fusers:
            from xray_tip.rwsc import Fuser
            self._fusers[weights] = Fuser(weights, device=self.device)
        return self._fusers[weights]

    def detector(self, run: str):
        if run not in self._dets:
            os.environ.setdefault("YOLO_VERBOSE", "False")
            from ultralytics import YOLO
            self._dets[run] = YOLO(str(self._det_weights(run)))
        return self._dets[run]

    def make_pair(self, item_id: str, bag_name: str, angle: float, flip: bool, seed: int) -> dict:
        """Size drawn from real PIDray boxes of the item's class and a random position with at least 90% of
        the item on the bag, both from `seed` (the same rules as the pairing file of the experiments)."""
        item = self.items_by_id[item_id]
        bag_path = self.pool_by_name[bag_name]
        rng = random.Random(seed)
        target = float(rng.choice(self.sizes[item.cls]))
        scale = min(max(target / S.rotated_long_side(item, angle, flip), ZOOM[0]), ZOOM[1])
        _, a = S.transform_item(item, angle, flip, scale)
        bm = S.bag_mask(cv2.imread(bag_path))
        (h, w), (H, W) = a.shape, bm.shape
        if h >= H or w >= W:
            raise ValueError(f"the item ({w} x {h} px) is larger than this bag ({W} x {H} px): try another seed")
        area = max(int((a > 0.5).sum()), 1)
        for _ in range(200):
            x0, y0 = rng.randrange(0, W - w), rng.randrange(0, H - h)
            if (bm[y0:y0 + h, x0:x0 + w] * (a > 0.5)).sum() / area >= MIN_INSIDE:
                break
        else:
            raise ValueError(f"no position with {MIN_INSIDE:.0%} of the item on this bag: try another seed or bag")
        return {"sample_id": "app", "background": bag_path, "instance_id": item_id, "cls": item.cls,
                "angle": float(angle), "flip": int(flip), "scale": float(scale), "x0": int(x0), "y0": int(y0),
                "target_long_side": round(target, 1)}

    def render(self, pair: dict, technique: str):
        """(image, bag, label box, calibrated?) for one technique."""
        _, _, method, calibrated, weights = next(m for m in METHODS if m[1] == technique)
        with self._lock:
            if weights:  # a network always gets the items it was trained on
                f = self.fuser(weights)
                bag, item, alpha, box = S.place(pair, self.items_by_id, f.calibration)
                return f(bag, item, alpha), bag, box, f.calibration is not None
            bag, item, alpha, box = S.place(pair, self.items_by_id, self.calibration if calibrated else None)
            return S.blend(bag, item, alpha, method), bag, box, calibrated

    def detect(self, run: str, img: np.ndarray):
        """[(class, confidence, (x0, y0, x1, y1))] at confidence >= 0.25."""
        with self._lock:
            res = self.detector(run).predict(img, imgsz=640, conf=0.25, verbose=False,
                                             device=0 if self.device == "cuda" else self.device)[0]
        return [(S.CLASSES[int(c)], float(s), tuple(int(v) for v in b)) for c, s, b in
                zip(res.boxes.cls.cpu().numpy(), res.boxes.conf.cpu().numpy(), res.boxes.xyxy.cpu().numpy())]


def zoom_slice(box, shape, margin: int = 60):
    x0, y0, x1, y1 = box
    side = max(x1 - x0, y1 - y0) + 2 * margin
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    return (slice(max(cy - side // 2, 0), min(cy + side // 2, shape[0])),
            slice(max(cx - side // 2, 0), min(cx + side // 2, shape[1])))


def rgb(img: np.ndarray) -> np.ndarray:
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


# ----------------------------------------------------------------------------- GUI

class App:
    def __init__(self, root: tk.Tk, engine: Engine):
        self.root, self.e = root, engine
        self.busy = False
        self.last: dict | None = None  # last result, for Save
        root.title("X-ray threat image synthesis: demo")
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        root.geometry(f"{min(1500, sw - 60)}x{min(920, sh - 90)}+20+10")
        root.minsize(min(1100, sw - 60), min(680, sh - 90))
        style = ttk.Style()
        style.configure("Go.TButton", font=("TkDefaultFont", 12, "bold"), padding=8)
        style.configure("Head.TLabel", font=("TkDefaultFont", 10, "bold"))

        side = ttk.Frame(root, padding=10)
        side.pack(side=tk.LEFT, fill=tk.Y)
        view = ttk.Frame(root, padding=(0, 10, 10, 10))
        view.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # 1. method
        ttk.Label(side, text="1. Method", style="Head.TLabel").pack(anchor="w")
        labels = [m[0] for m in engine.methods] + [ALL_LABEL]
        self.method = ttk.Combobox(side, values=labels, state="readonly", width=46)
        self.method.set(labels[0])
        self.method.pack(anchor="w", fill=tk.X, pady=(2, 0))
        if engine.missing:
            ttk.Label(side, text=f"(weights missing, not listed: {', '.join(engine.missing)})",
                      foreground="#a33").pack(anchor="w")

        # 2. bag
        ttk.Label(side, text="2. Background bag (PIDray)", style="Head.TLabel").pack(anchor="w", pady=(14, 0))
        row = ttk.Frame(side)
        row.pack(anchor="w", fill=tk.X, pady=(2, 0))
        self.bag = ttk.Combobox(row, values=sorted(engine.pool_by_name), width=30)
        self.bag.pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(row, text="Choose random", command=self.random_bag).pack(side=tk.LEFT, padx=(6, 0))
        ttk.Label(side, text=f"{len(engine.pool):,} allowed bags; type a file name or pick one",
                  foreground="#666").pack(anchor="w")
        self.bag_thumb = ttk.Label(side)
        self.bag_thumb.pack(anchor="w", pady=(4, 0))
        self.bag.bind("<<ComboboxSelected>>", lambda _: self.update_bag_thumb())
        self.bag.bind("<Return>", lambda _: self.update_bag_thumb())

        # 3. item
        ttk.Label(side, text="3. Scanned threat item (our lab scans)", style="Head.TLabel").pack(anchor="w", pady=(14, 0))
        row = ttk.Frame(side)
        row.pack(anchor="w", fill=tk.X, pady=(2, 0))
        ttk.Label(row, text="class").pack(side=tk.LEFT)
        self.cls = ttk.Combobox(row, values=["any", *S.CLASSES], state="readonly", width=9)
        self.cls.set("any")
        self.cls.pack(side=tk.LEFT, padx=(4, 8))
        self.cls.bind("<<ComboboxSelected>>", lambda _: self.filter_items())
        self.item = ttk.Combobox(row, state="readonly", width=20)
        self.item.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.item.bind("<<ComboboxSelected>>", lambda _: self.update_item_thumb())
        ttk.Button(row, text="Choose random", command=self.random_item).pack(side=tk.LEFT, padx=(6, 0))
        self.item_thumb = ttk.Label(side)
        self.item_thumb.pack(anchor="w", pady=(4, 0))

        # 4. placement
        ttk.Label(side, text="4. Placement", style="Head.TLabel").pack(anchor="w", pady=(14, 0))
        row = ttk.Frame(side)
        row.pack(anchor="w", fill=tk.X, pady=(2, 0))
        ttk.Label(row, text="rotation").pack(side=tk.LEFT)
        self.angle = tk.DoubleVar(value=30.0)
        ttk.Scale(row, from_=0, to=360, variable=self.angle, length=150,
                  command=lambda v: self.angle_txt.config(text=f"{float(v):3.0f} deg")).pack(side=tk.LEFT, padx=4)
        self.angle_txt = ttk.Label(row, text=" 30 deg", width=8)
        self.angle_txt.pack(side=tk.LEFT)
        self.flip = tk.BooleanVar(value=False)
        ttk.Checkbutton(row, text="mirror", variable=self.flip).pack(side=tk.LEFT, padx=(6, 0))
        row = ttk.Frame(side)
        row.pack(anchor="w", fill=tk.X, pady=(4, 0))
        ttk.Label(row, text="size and position seed").pack(side=tk.LEFT)
        self.seed = tk.IntVar(value=0)
        ttk.Spinbox(row, from_=0, to=999999, textvariable=self.seed, width=8).pack(side=tk.LEFT, padx=4)
        ttk.Button(row, text="Choose random", command=self.random_placement).pack(side=tk.LEFT, padx=(2, 0))
        ttk.Label(side, text="size drawn from real PIDray boxes of the class; position with\n"
                             "at least 90% of the item on the bag (same rules as the experiments)",
                  foreground="#666").pack(anchor="w")

        # 5. detector
        ttk.Label(side, text="5. Detector (optional)", style="Head.TLabel").pack(anchor="w", pady=(14, 0))
        self.det = ttk.Combobox(side, values=[d[0] for d in engine.detectors], state="readonly", width=46)
        self.det.set("none")
        self.det.pack(anchor="w", fill=tk.X, pady=(2, 0))
        ttk.Label(side, text="draws a trained YOLO26s detector's predictions on the result",
                  foreground="#666").pack(anchor="w")

        # actions
        ttk.Button(side, text="Randomize everything", command=self.random_all).pack(fill=tk.X, pady=(18, 0))
        self.go = ttk.Button(side, text="GO", style="Go.TButton", command=self.run)
        self.go.pack(fill=tk.X, pady=(8, 0))
        self.save = ttk.Button(side, text="Save result to outputs/app/", command=self.save_result, state=tk.DISABLED)
        self.save.pack(fill=tk.X, pady=(8, 0))
        self.status = ttk.Label(side, text="", wraplength=360, justify=tk.LEFT)
        self.status.pack(anchor="w", pady=(14, 0))
        ttk.Label(side, text=f"device: {engine.device}", foreground="#666").pack(anchor="w", side=tk.BOTTOM)

        # result view: a line describing the result, then the matplotlib figure with its zoom / pan toolbar
        self.info = ttk.Label(view, text="", justify=tk.LEFT, wraplength=1000)
        self.info.pack(side=tk.TOP, anchor="w")
        self.fig = Figure(figsize=(10, 8), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, master=view)
        toolbar = NavigationToolbar2Tk(self.canvas, view, pack_toolbar=False)
        toolbar.update()
        toolbar.pack(side=tk.BOTTOM, fill=tk.X)
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        view.bind("<Configure>", lambda ev: self.info.config(wraplength=max(ev.width - 20, 300)))
        self.fig.text(0.5, 0.5, "Choose a method, a bag and an item, then press GO.",
                      ha="center", va="center", fontsize=14, color="0.4")
        self.canvas.draw()

        root.bind("<Return>", lambda _: self.run())
        self.filter_items()
        self.random_bag()
        self.item.set(self.item["values"][0])
        self.update_item_thumb()
        self.go.config(state=tk.DISABLED)
        self.set_status("Loading the real PIDray size distribution (about 30 s the first time, cached after)...")
        threading.Thread(target=self._load_sizes, daemon=True).start()

    # ------------------------------------------------------------------ choices
    def _load_sizes(self):
        try:
            self.e.load_sizes()
            self.root.after(0, lambda: (self.go.config(state=tk.NORMAL), self.set_status("Ready: press GO.")))
        except Exception as ex:  # noqa: BLE001
            self.root.after(0, lambda: self.set_status(f"Could not load the size distribution: {ex}", error=True))

    def set_status(self, text: str, error: bool = False):
        self.status.config(text=text, foreground="#a00" if error else "")

    def item_label(self, it: S.Item) -> str:
        return f"{it.instance_id}  ({it.cls})"

    def item_id(self) -> str:
        return self.item.get().split()[0]

    def filter_items(self):
        c = self.cls.get()
        vals = [self.item_label(i) for i in self.e.items if c == "any" or i.cls == c]
        self.item["values"] = vals
        if self.item.get() not in vals:
            self.item.set(vals[0])
            self.update_item_thumb()

    def random_item(self):
        self.item.set(random.choice(self.item["values"]))
        self.update_item_thumb()

    def random_bag(self):
        self.bag.set(Path(random.choice(self.e.pool)).name)
        self.update_bag_thumb()

    def random_placement(self):
        self.seed.set(random.randrange(1_000_000))
        a = random.uniform(0, 360)
        self.angle.set(a)
        self.angle_txt.config(text=f"{a:3.0f} deg")
        self.flip.set(random.random() < 0.5)

    def random_all(self):
        self.random_bag()
        self.random_item()
        self.random_placement()

    def _thumb(self, img: np.ndarray, size: int) -> ImageTk.PhotoImage:
        pil = Image.fromarray(rgb(img))
        pil.thumbnail((size, size))
        return ImageTk.PhotoImage(pil)

    def update_item_thumb(self):
        it = self.e.items_by_id[self.item_id()]
        self._item_img = self._thumb(it.image, 120)
        self.item_thumb.config(image=self._item_img)

    def update_bag_thumb(self):
        p = self.e.pool_by_name.get(self.bag.get().strip())
        if p is None:
            self.bag_thumb.config(image="", text="(not in the bag pool)")
            return
        self._bag_img = self._thumb(cv2.imread(p), 120)
        self.bag_thumb.config(image=self._bag_img, text="")

    # ------------------------------------------------------------------ run
    def run(self):
        if self.busy or str(self.go["state"]) == tk.DISABLED:
            return
        bag_name = self.bag.get().strip()
        if bag_name not in self.e.pool_by_name:
            messagebox.showerror("Unknown bag", f"{bag_name!r} is not one of the {len(self.e.pool):,} allowed bags. "
                                                "Pick one from the list or press 'Choose random'.")
            return
        try:
            seed = int(self.seed.get())
        except (tk.TclError, ValueError):
            messagebox.showerror("Seed", "The seed must be a whole number.")
            return
        label = self.method.get()
        techniques = [m[1] for m in self.e.methods] if label == ALL_LABEL else \
            [next(m[1] for m in self.e.methods if m[0] == label)]
        det_run = dict(self.e.detectors)[self.det.get()]
        args = (techniques, self.item_id(), bag_name, float(self.angle.get()), bool(self.flip.get()), seed, det_run)
        self.busy = True
        self.go.config(state=tk.DISABLED)
        self.save.config(state=tk.DISABLED)
        self.set_status("Rendering..." + (" (the first use of a network or detector loads it: a few seconds)"))
        self.root.config(cursor="watch")
        threading.Thread(target=self._work, args=args, daemon=True).start()

    def _work(self, techniques, item_id, bag_name, angle, flip, seed, det_run):
        try:
            t0 = time.perf_counter()
            pair = self.e.make_pair(item_id, bag_name, angle, flip, seed)
            results = {t: self.e.render(pair, t) for t in techniques}
            dets = None
            if det_run and len(techniques) == 1:
                dets = self.e.detect(det_run, results[techniques[0]][0])
            res = {"pair": pair, "results": results, "det_run": det_run, "dets": dets,
                   "seconds": time.perf_counter() - t0}
            self.root.after(0, lambda: self._done(res))
        except Exception as ex:  # noqa: BLE001
            msg = f"{type(ex).__name__}: {ex}"
            self.root.after(0, lambda: self._failed(msg))

    def _failed(self, msg: str):
        self.busy = False
        self.root.config(cursor="")
        self.go.config(state=tk.NORMAL)
        self.set_status(f"Cannot render: {msg}", error=True)

    def _done(self, res: dict):
        self.busy = False
        self.root.config(cursor="")
        self.go.config(state=tk.NORMAL)
        self.last = res
        self.save.config(state=tk.NORMAL)
        pair, results = res["pair"], res["results"]
        if len(results) == 1:
            self.draw_single(res)
        else:
            self.draw_all(res)
        it = pair["instance_id"]
        lines = [f"item {it} ({pair['cls']})  |  bag {Path(pair['background']).name}  |  rotation {pair['angle']:.0f} deg"
                 f"{', mirrored' if pair['flip'] else ''}, zoom {pair['scale']:.2f}, position ({pair['x0']}, {pair['y0']})"
                 f"  |  {res['seconds']:.1f} s on {self.e.device}"]
        if res["dets"] is not None:
            found = ", ".join(f"{c} {s:.2f}" for c, s, _ in res["dets"]) or "nothing"
            lines.append(f"detector {res['det_run']}: {found}  (true class: {pair['cls']})")
        if len(results) > 1:
            lines.append("same item, bag and position blended by every method (zoom on the item)")
        if res["det_run"] and len(results) > 1:
            lines.append("detector skipped: choose a single method to see its predictions")
        self.info.config(text="\n".join(lines))
        self.set_status("Done. Use the toolbar below the image to zoom and pan; Save writes the image and its "
                        "YOLO label.")

    def draw_single(self, res: dict):
        (t, (img, bag, box, cal)), = res["results"].items()
        name = next(m[0] for m in METHODS if m[1] == t)
        shown = img.copy()
        cv2.rectangle(shown, box[:2], box[2:], (0, 0, 255), 2)
        for c, s, b in res["dets"] or []:
            cv2.rectangle(shown, b[:2], b[2:], (230, 130, 0), 2)
            cv2.putText(shown, f"{c} {s:.2f}", (b[0], max(b[1] - 6, 14)), cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                        (230, 130, 0), 2)
        sl = zoom_slice(box, bag.shape)
        diff = cv2.applyColorMap(np.clip(np.abs(img.astype(int) - bag.astype(int)).max(2) * 4, 0, 255)
                                 .astype(np.uint8), cv2.COLORMAP_INFERNO)
        self.fig.clear()
        gs = self.fig.add_gridspec(2, 6, height_ratios=[1.35, 1], hspace=0.12, wspace=0.08,
                                   left=0.01, right=0.99, top=0.93, bottom=0.01)
        det_note = f", detector boxes blue" if res["dets"] is not None else ""
        panels = [(gs[0, :3], bag, "background bag (before)"),
                  (gs[0, 3:], shown, f"result: {name}\n(label box red{det_note})"),
                  (gs[1, :2], bag[sl], "zoom: before"),
                  (gs[1, 2:4], img[sl], f"zoom: after ({'calibrated' if cal else 'raw'} item)"),
                  (gs[1, 4:], diff[sl], "what changed  |after - before| x 4")]
        for spec, im, title in panels:
            ax = self.fig.add_subplot(spec)
            ax.imshow(rgb(im))
            ax.set_title(title, fontsize=10)
            ax.axis("off")
        self.canvas.draw()

    def draw_all(self, res: dict):
        results = res["results"]
        first = next(iter(results.values()))
        bag, box = first[1], first[2]
        sl = zoom_slice(box, bag.shape)
        tiles = [("background bag", bag[sl])] + [
            (next(m[0] for m in METHODS if m[1] == t).replace("  ", "\n"), r[0][sl]) for t, r in results.items()]
        cols = 3
        rows = -(-len(tiles) // cols)
        self.fig.clear()
        self.fig.subplots_adjust(left=0.01, right=0.99, top=0.94, bottom=0.01, hspace=0.3, wspace=0.05)
        for k, (title, im) in enumerate(tiles):
            ax = self.fig.add_subplot(rows, cols, k + 1)
            ax.imshow(rgb(im))
            ax.set_title(title, fontsize=9)
            ax.axis("off")
        self.canvas.draw()

    def save_result(self):
        if not self.last:
            return
        SAVE_DIR.mkdir(parents=True, exist_ok=True)
        pair = self.last["pair"]
        stem0 = f"{pair['instance_id']}_{Path(pair['background']).stem}"
        written = []
        for t, (img, bag, box, _) in self.last["results"].items():
            stem = SAVE_DIR / f"{stem0}_{t}"
            cv2.imwrite(str(stem.with_suffix(".png")), img)
            stem.with_suffix(".txt").write_text(S.yolo_line(pair["cls"], box, bag.shape[1], bag.shape[0]))
            written.append(stem.with_suffix(".png"))
        fig_path = SAVE_DIR / f"{stem0}_{'all' if len(written) > 1 else next(iter(self.last['results']))}_view.png"
        self.fig.savefig(fig_path, dpi=130)
        self.set_status(f"Saved {len(written)} image(s) with YOLO labels and the view to {to_repo_path(SAVE_DIR)}/")


# ----------------------------------------------------------------------------- entry point

def check_setup() -> list[str]:
    problems = []
    if LIB_ROOT != ROOT:
        problems.append("The installed xray_tip belongs to another checkout: run `uv sync` in this folder.")
    if not Path("pidray/train").is_dir():
        problems.append(f"pidray/train/ is missing: download and extract pidray.zip ({DOWNLOAD_HINT}).")
    if not (REAL / "splits" / "backgrounds_train.txt").exists():
        problems.append("data/pidray_yolo/ is missing: run notebook 02 once (under 1 min), e.g.\n"
                        "uv run jupyter nbconvert --to notebook --execute --inplace notebooks/02_pidray_dataset.ipynb")
    return problems


def run_check(device: str | None) -> int:
    """Headless setup check (for scripts and coding agents): every available method renders one image."""
    problems = check_setup()
    if problems:
        print("NOT READY:\n" + "\n".join(problems))
        return 1
    try:
        import tkinter  # noqa: F401  the window toolkit
    except ImportError as ex:
        print(f"NOT READY: tkinter is missing ({ex}); start the app with `uv run python app.py`")
        return 1
    engine = Engine(device)
    print(f"device {engine.device}; {len(engine.items)} items, {len(engine.pool):,} bags")
    engine.load_sizes()
    pair = engine.make_pair("scan13_i1", Path(sorted(engine.pool)[0]).name, 30.0, False, 0)
    for m in engine.methods:
        t0 = time.perf_counter()
        img, _, box, _ = engine.render(pair, m[1])
        print(f"  {m[1]:22s} {img.shape[1]} x {img.shape[0]} px, label box {box}, {time.perf_counter() - t0:.2f} s")
    if engine.missing:
        print(f"methods without weights (left out of the app): {engine.missing}")
    det = [d for d in engine.detectors if d[1]]
    print(f"detectors available: {[d[1] for d in det]}")
    print("READY: start the app with `uv run python app.py`")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--device", default=None, help='"cpu", "cuda" or "mps" (default: automatic)')
    ap.add_argument("--check", action="store_true",
                    help="no window: render one image with every available method, print the result and exit "
                         "(0 = the app is ready)")
    args = ap.parse_args()
    if args.check:
        sys.exit(run_check(args.device))

    if sys.platform == "win32":  # sharp text on high-DPI Windows screens
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:  # noqa: BLE001
            pass
    problems = check_setup()
    if problems:
        print("\n".join(problems), file=sys.stderr)
        try:
            r = tk.Tk()
            r.withdraw()
            messagebox.showerror("Setup incomplete", "\n\n".join(problems))
        except tk.TclError:
            pass
        sys.exit(1)
    print("loading items and the bag pool...", flush=True)
    engine = Engine(args.device)
    root = tk.Tk()
    App(root, engine)
    print(f"ready (device {engine.device})", flush=True)
    root.mainloop()


if __name__ == "__main__":
    main()
