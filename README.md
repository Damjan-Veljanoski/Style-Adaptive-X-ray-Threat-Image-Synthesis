# Style-Adaptive X-ray Threat Image Synthesis

We scan threat items (knives, wrenches, scissors) on their own, insert them into real X-ray images of benign bags with a learned, style-adaptive fusion network (our reimplementation of RWSC-Fusion), label them automatically, and test whether the synthetic images make a detector better at finding threats in **real** X-ray test images.

![The same item, bag and position blended by every method: alpha paste, multiplicative TIP (B), calibrated multiplicative (B+), RWSC-Fusion first version (C v2), RWSC-Fusion v3 (C3), concatenation ablation v3 (D3)](assets/readme/method_comparison.jpg)

*The same item, bag and position blended by every method. From left: the bag, a plain paste, multiplicative threat image projection (B), the calibrated composite (B+), the first RWSC-Fusion (C v2, dotted and over-saturated items), the final RWSC-Fusion (C3), and the concatenation ablation (D3).*

---

## Quick start

> **The main way to test the project is the desktop app `app.py`:** choose a blending method, a bag and a scanned threat item (from drop-down lists, or with *Choose random*), press **GO**, and the result is shown next to the original bag. See [Run the app](#run-the-app-the-main-way-to-test-the-project). The [notebooks](#the-notebooks) are the second way: they walk through every step of the pipeline and the experiments.

**Let an AI coding agent set it up for you.** The repository has setup instructions written for coding agents: [`AGENTS.md`](AGENTS.md) (read by Codex, Cursor, Copilot and most agents) and [`CLAUDE.md`](CLAUDE.md) (read by Claude Code; it loads `AGENTS.md`). Clone the repository, open an agent in its folder, and ask it, for example: *"Set up this project for me following AGENTS.md."* The agent installs the environment, asks you to download the two data files from Google Drive in your browser (or finds them in your Downloads folder), checks and extracts them, builds the dataset, and confirms with `uv run python app.py --check` (prints `READY`). Then start the app yourself with `uv run python app.py`. *(Every command in `AGENTS.md` comes from the tested setup below and `app.py --check` was run on Windows; the agent instructions themselves were not run end to end from a fresh clone, and the optional `gdown` download in them was not tested.)*

To do it by hand, the shortest path to the app (details for each operating system in [Setup](#setup)):

1. Install [Git](https://git-scm.com/downloads) and [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. Clone this repository and run `uv sync` in it (installs Python 3.11 and every package from `uv.lock`).
3. Download `pidray.zip` and `xray_tip_artifacts.zip` from the [Google Drive folder "rwsc"](https://drive.google.com/drive/folders/1e0Y8jLstm2m9PeiZoF5zKk0l12A0lyI8?usp=sharing) into the repository folder and extract both there ([Download the data and trained models](#download-the-data-and-trained-models)).
4. Build the YOLO version of PIDray once (notebook 02, under 1 min): `uv run jupyter nbconvert --to notebook --execute --inplace notebooks/02_pidray_dataset.ipynb`
5. **Start the app: `uv run python app.py`**

## Run the app (the main way to test the project)

![The app: method, bag and item chosen on the left; the bag before, the result with its automatic label (red) and a detector's prediction (blue), and zooms on the item on the right](assets/readme/app.jpg)

The app needs the four setup steps of the [Quick start](#quick-start) (`uv sync`, both downloads extracted, notebook 02 run once). Then, from the repository folder:

**Windows** (PowerShell):

```powershell
cd Style-Adaptive-X-ray-Threat-Image-Synthesis
```

```powershell
uv run python app.py
```

**macOS** (Terminal, zsh):

```zsh
cd Style-Adaptive-X-ray-Threat-Image-Synthesis
uv run python app.py
```

**Linux** (bash, in a desktop session):

```bash
cd Style-Adaptive-X-ray-Threat-Image-Synthesis
uv run python app.py
```

`uv run python app.py --check` checks the setup without opening a window: it renders one image with every available method and ends with `READY` (or says which setup step is missing). Add `--device cpu` to force the CPU (`uv run python app.py --device cpu`); by default the app uses an NVIDIA GPU, else Apple MPS, else the CPU. No GPU is needed: on the CPU the first RWSC-Fusion image takes about 2.5 s (loading the network), every later one about 0.2 s.

How to use it:

| control | what it does |
|---|---|
| **1. Method** | the blending method: RWSC-Fusion v3 (C3, our final model), the concatenation ablation v3 (D3), multiplicative TIP (B), calibrated multiplicative (B+), noise-matched calibrated multiplicative (F), the first-version networks (C v2, D v2), a plain paste, or **Compare all methods side by side** (the same item, bag and position blended by every method) |
| **2. Background bag** | one of the 14,861 PIDray bags allowed for synthesis: pick from the list, type a file name (for example `xray_00929.png`), or press **Choose random**; a thumbnail shows the bag |
| **3. Scanned threat item** | one of the 44 items we scanned in the lab (knives, wrenches, scissors); the *class* list narrows the item list, **Choose random** picks an item of that class; a thumbnail shows the cutout |
| **4. Placement** | rotation and mirror; the *size and position seed* draws the item's size from the real PIDray boxes of its class and a position with at least 90% of the item on the bag (the same rules as the training sets); **Choose random** changes rotation, mirror and seed |
| **5. Detector** (optional) | draws the predictions of one of our trained YOLO26s detectors (A, B, B+, C3 or D3, seed 0) on the result, to see whether it finds the inserted item |
| **Randomize everything** | random bag, item and placement |
| **GO** (or Enter) | renders and shows: the bag before, the result with its automatic YOLO label box (red) and the detector's boxes (blue), and zooms on the item before / after / what changed |
| **Save result** | writes the image(s), their YOLO label files and the shown view to `outputs/app/` |

The toolbar under the image zooms and pans (magnifier, cross arrows; the house resets the view). The line above the image gives the item, the bag, the rotation, zoom and position, the time taken and the detector's output.

Notes:

- **First start:** the app computes the size distribution of the real PIDray boxes once (about 30 s; GO is enabled when it is done) and caches it in `outputs/app/real_sizes.npz`, so later starts take a few seconds.
- **The first use of a network or detector** loads it (a few seconds); after that one image takes about 0.2 s on our GPU.
- A method whose generator weights are missing (no `runs/rwsc/` from `xray_tip_artifacts.zip`) is left out of the list and named under it; if `pidray/` or `data/pidray_yolo/` is missing, the app says which step to do and closes.
- **Linux** needs a graphical desktop (X11 or Wayland); over SSH or on a headless server there is no window to open, so use the [notebooks](#the-notebooks) instead. Under WSL2 on Windows 11 the window opens through WSLg.
- The app uses the same library code as notebook 09 (`xray_tip.synthesis`, `xray_tip.rwsc`), so its images are the ones the training sets were made with. The GUI is tkinter and matplotlib, already installed by `uv sync`; nothing else is needed.

*Tested on Windows 11 (RTX 5070): every method, the all-methods comparison, the detectors, Save, and the CPU path (`--device cpu`). On Linux (Ubuntu under WSL2) we checked that uv's Python 3.11 opens a tkinter / matplotlib window; the full app was not run there. macOS was not tested (uv's Python for macOS includes tkinter).*

## Requirements

- **Git** and **uv** (uv installs Python 3.11 itself; no Python, conda or CUDA toolkit needs to be installed beforehand).
- **Disk:** the two downloads are 13.0 GB; extracted they take another 13.3 GB (`pidray.zip` is stored without compression), so plan for about **27 GB** during setup and about 13 GB after deleting the zip files. The YOLO dataset built by notebook 02 uses hard links (almost no extra space; about 7 GB of copies on file systems without hard links). Each full synthetic set you render takes about 1 GB.
- **GPU:** an NVIDIA GPU with CUDA 12.8 support is needed **for training only** (detector and fusion network). The demo, the result notebooks and the image analyses run on the CPU or on Apple Silicon (MPS). All results were produced on one RTX 5070 (12 GB).

## Setup

All commands are run from the repository folder (the folder that holds this README). After the setup for your system: [download and extract the data](#download-the-data-and-trained-models), run notebook 02 once, then **start the app with `uv run python app.py`** ([Run the app](#run-the-app-the-main-way-to-test-the-project)).

### Windows 10/11 (PowerShell)

Install uv (command from the uv documentation), then open a **new** PowerShell window:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

```powershell
git clone https://github.com/Damjan-Veljanoski/Style-Adaptive-X-ray-Threat-Image-Synthesis.git
```

```powershell
cd Style-Adaptive-X-ray-Threat-Image-Synthesis
```

```powershell
uv sync
```

```powershell
uv run python -c "import torch, xray_tip; from xray_tip.paths import pick_device; print(torch.__version__, torch.cuda.is_available(), pick_device())"
```

On a machine with an NVIDIA GPU this prints `2.11.0+cu128 True cuda`. The lock file installs the CUDA 12.8 build of PyTorch on Windows (the plain PyPI wheel would be CPU-only). After [downloading the data](#download-the-data-and-trained-models) and running notebook 02 once, start the app (main way to test) or Jupyter (the notebooks):

```powershell
uv run python app.py
```

```powershell
uv run jupyter lab
```

If extracting `pidray.zip` fails with long file names, enable long paths once (administrator PowerShell) and extract again: `New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" -Name LongPathsEnabled -Value 1 -PropertyType DWORD -Force` *(not needed on the machine we tested; not run)*.

*Tested on Windows 11 with an RTX 5070 (NVIDIA driver 621.40): every command above was run (the clone from a local copy of the repository, not from GitHub).*

### macOS (zsh)

*Not run: the team did not run the project on macOS.* On macOS the lock file installs the default PyPI build of PyTorch (Apple Silicon; there are no CUDA builds for macOS), which uses Apple's MPS or the CPU. The app, the demo and the analyses are expected to work there: the CPU path was checked on Windows. Training is not practical without an NVIDIA GPU.

```zsh
curl -LsSf https://astral.sh/uv/install.sh | sh
git clone https://github.com/Damjan-Veljanoski/Style-Adaptive-X-ray-Threat-Image-Synthesis.git
cd Style-Adaptive-X-ray-Threat-Image-Synthesis
uv sync
uv run python -c "import torch, xray_tip; from xray_tip.paths import pick_device; print(torch.__version__, pick_device())"
# after downloading the data (next section) and running notebook 02 once:
uv run python app.py      # the app: main way to test
uv run jupyter lab        # the notebooks
```

### Linux (bash)

*Tested on Ubuntu 26.04 under WSL2 on the same machine (RTX 5070): uv install, clone (from a local copy), `uv sync`, the check line (prints `2.11.0+cu128 True`), extraction with `python3 -m zipfile` and notebooks 00, 02 and 09 run with `nbconvert`; `jupyter lab` itself was not started there, and of the app only its window toolkit was checked (uv's Python opens a tkinter / matplotlib window through WSLg). Native Linux was not tested.* The lock file installs the CUDA 12.8 build of PyTorch (x86_64 and aarch64 wheels); you need an NVIDIA driver that supports CUDA 12.8.

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
git clone https://github.com/Damjan-Veljanoski/Style-Adaptive-X-ray-Threat-Image-Synthesis.git
cd Style-Adaptive-X-ray-Threat-Image-Synthesis
uv sync
uv run python -c "import torch, xray_tip; print(torch.__version__, torch.cuda.is_available())"
# after downloading the data (next section) and running notebook 02 once:
uv run python app.py      # the app: main way to test (needs a desktop session)
uv run jupyter lab        # the notebooks
```

**WSL2:** keep the repository and the data on the Linux file system (for example under `~/`), not under `/mnt/c`: reading 47,000 images through `/mnt/c` is very slow.

### Without uv

*Not run.* A plain virtual environment with Python 3.11 works too; install PyTorch first, then the project in editable mode:

```bash
python3.11 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\Activate.ps1
pip install torch==2.11.0 torchvision==0.26.0 --index-url https://download.pytorch.org/whl/cu128   # Windows and Linux
pip install torch==2.11.0 torchvision==0.26.0                                                       # macOS
pip install -e .
```

`pip install -e .` installs the other dependencies at the versions pinned in `pyproject.toml`; only `uv.lock` pins every indirect package as well.

## Download the data and trained models

The PIDray images and everything we trained or measured are too large for git. They are in one Google Drive folder:

**<https://drive.google.com/drive/folders/1e0Y8jLstm2m9PeiZoF5zKk0l12A0lyI8?usp=sharing>** (folder name **rwsc**)

**Download both files:**

| file | size | contents | SHA-256 |
|---|---|---|---|
| `pidray.zip` | 11.65 GB (11,650,583,317 bytes) | the PIDray dataset as released by its authors: `pidray/annotations/` (4 COCO JSON files), `pidray/train/`, `pidray/easy/`, `pidray/hard/`, `pidray/hidden/` (47,677 PNG images) | `b8e460a4d0726699c5c48dedd1cd07278537cf3bfb4f06b2298398e2fd141022` |
| `xray_tip_artifacts.zip` | 1.35 GB (1,351,992,159 bytes; 1.62 GB extracted) | `yolo26s.pt` (pretrained detector), 6 trained fusion networks (`runs/rwsc/`), the 26 detector runs of the final comparison with their `best.pt`, metrics, logs and error galleries (`runs/detect/`), all result tables and figures (`runs/analysis/`), and the first 100 images of six synthetic sets (`data/synth_samples/`) | `91b4c7d96a38d486c16d96c2ef4d25f738c4a7bbb95f1f511eba88f9942e3f14` |

**Where to put them:** move both zip files into the repository root (the folder that holds `README.md`) and extract them there. The paths inside the archives start at the repository root, so every folder lands in the right place.

Windows (PowerShell; `tar` ships with Windows 10 and 11 and handles the large ZIP64 file; do not use `Expand-Archive`, which is very slow for 47,000 files):

```powershell
tar -xf pidray.zip
```

```powershell
tar -xf xray_tip_artifacts.zip
```

macOS and Linux *(`unzip` not run: it was not installed on our Linux test system; the Python alternative below was run there)*:

```bash
unzip pidray.zip
unzip xray_tip_artifacts.zip
```

If `unzip` is not installed (as on a fresh Ubuntu), Python's built-in module does the same:

```bash
python3 -m zipfile -e pidray.zip .
python3 -m zipfile -e xray_tip_artifacts.zip .
```

Optionally check the downloads before extracting. Windows (run): `Get-FileHash pidray.zip -Algorithm SHA256`; macOS *(not run)*: `shasum -a 256 pidray.zip xray_tip_artifacts.zip`; Linux (run): `sha256sum pidray.zip xray_tip_artifacts.zip`. Compare with the table above.

After extracting, the repository looks like this:

```
<repo root>/
├── README.md
├── pidray/annotations/, train/, easy/, hard/, hidden/        from pidray.zip
├── runs/rwsc/..., runs/detect/..., runs/analysis/            from xray_tip_artifacts.zip
├── data/synth_samples/...                                    from xray_tip_artifacts.zip
└── yolo26s.pt                                                from xray_tip_artifacts.zip
```

Then **run notebook 00** to confirm everything is in place. The zip files can be deleted after extraction.

The extraction commands for Windows were tested on the local copies of both archives (both checksums match); downloading from Google Drive was not tested by us. The run records inside the archive (`args.yaml`, `snapshot/`, logs) keep the absolute paths of the machine the runs were made on: they are records, not settings, and nothing reads them.

**PIDray** is the property of its authors (Zhang et al., IJCV 2023; Wang et al., ICCV 2021) and is for academic use under their terms. `pidray.zip` is the team's copy of their original release; the official source is the authors' Google Drive file `pidray.zip` (file id `1UMq0CP20lKcraOTvsFMjiLjPfDam9jAp`, <https://drive.google.com/file/d/1UMq0CP20lKcraOTvsFMjiLjPfDam9jAp>), linked from the authors' code repository <https://github.com/lutao2021/PIDray>.

## The notebooks

The second way to test the project, after [the app](#run-the-app-the-main-way-to-test-the-project): ten Jupyter notebooks that show every step of the pipeline with figures, from the lab scans to the final comparison. Start Jupyter from the repository folder (the same command on Windows, macOS and Linux):

```powershell
uv run jupyter lab
```

Open `notebooks/00_setup_and_data_check.ipynb` first: it checks that every downloaded file is in place.

### Step-by-step demo (notebook 09)

`notebooks/09_demo_pipeline.ipynb` does what the app does, one step at a time with a figure for each step. One settings cell holds every choice:

| setting | what it does |
|---|---|
| `ITEM_ID` | which of the 44 lab items (for example `scan13_i1`; all are shown in step 2), or `None` and `ITEM_CLASS` / `ITEM_INDEX` |
| `BACKGROUND` / `BACKGROUND_SEED` | a PIDray bag by file name, or a random one from the 14,861 allowed bags |
| `ANGLE`, `FLIP`, `SCALE` or `TARGET_LONG_SIDE` | rotation, mirror, and the size (by default drawn from real PIDray boxes of the same class) |
| `POSITION` | top-left corner in the bag, or `None` for a random position with at least 90% of the item on the bag |
| `CALIBRATION` | `"auto"`, or force the item calibration on or off for the non-learned techniques |
| `TECHNIQUE` | `alpha`, `multiplicative`, `multiplicative_cal`, `multiplicative_noise`, `rwsc_v3`, `concat_v3`, `rwsc_v2`, `concat_v2`, or `"all"` |
| `DETECTOR_RUN`, `SAVE`, `DEVICE` | show a trained detector's predictions; save to `outputs/demo/`; force `"cpu"` |

Each step shows a figure: the item (raw scan, hand-drawn polygon, mask, cutout), the bag and its allowed region, flip / rotation / resizing with the real size distribution, the placement, the calibrated item, the fused image and what it changed, the automatic YOLO label, and the detector's prediction. The last section has the same choices as widgets (they need a live Jupyter session). The notebook runs in about 30 s on our GPU and also completes on the CPU.

![Demo, step 7: one knife blended into the same bag by all eight techniques](assets/readme/demo_techniques.jpg)

### All ten notebooks: the full pipeline

The notebooks in `notebooks/`, in pipeline order. With the default settings each one only reads existing data (or writes small results to `outputs/`), and they were all executed that way, so they show results on GitHub. Slow or overwriting steps have a flag in the settings cell that is `False` by default.

| # | notebook | contents | needs | default run time | flags for the long steps |
|---|---|---|---|---|---|
| 00 | `00_setup_and_data_check` | environment and device; checklist of every file from the Drive bundle | nothing | seconds | none |
| 01 | `01_lab_item_library` | raw scans, hand-drawn polygons, masks, cutouts; rebuild of `data/lab/`; the 44 items | git only | seconds | `REBUILD` |
| 02 | `02_pidray_dataset` | PIDray to YOLO, splits, leakage rule, label check | `pidray/` | seconds; first build 44 s (Windows), 3 s (Linux) | `REBUILD` |
| 03 | `03_synthesis_protocol` | bag region, size distribution, geometry, pairing file, item calibration | `pidray/`, notebook 02 | about 10 s (5.5 min with both flags) | `MAKE_PAIRINGS`, `FIT_CALIBRATION` |
| 04 | `04_rwsc_fusion` | network, losses, CPU loss checks, training loop, generator checks, colour check, loss-test table | Drive bundle, notebook 02 | about 20 s | `RUN_TRAINING` |
| 05 | `05_render_synthetic_sets` | rendering from the pairing file, contact sheets, render checks | Drive bundle, notebook 02 | about 15 s (20-image render) | `RENDER_FULL_SET`, `CHECK_FULL_SETS` |
| 06 | `06_synthesis_quality` | style, FID/KID, background preservation, gates G1-G5, Q^AB/F, analysis by class / overlap / scale / location | Drive bundle; recomputing needs full sets | about 10 s (saved results) | `RECOMPUTE_*` |
| 07 | `07_detector_experiments` | shared detector settings, one experiment end to end, the 26 runs with the exact call for each, run checks | Drive bundle | about 10 s | `RUN_SMOKE_TEST`, `RUN_TRAINING` |
| 08 | `08_results_and_analysis` | three-seed comparison and reading rule, per-class tables, knife confusion, scissors on test_hidden, item statistics per split | Drive bundle, notebook 02 | about 20 s | `RECOMPUTE_*` |
| 09 | `09_demo_pipeline` | step-by-step demo (the app shows the same in one window) | `pidray/`, notebook 02, generator weights | about 30 s | `SAVE` |

Run a notebook without the browser (the outputs are saved into the notebook):

```powershell
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/02_pidray_dataset.ipynb
```

**Reproducing the final comparison from scratch** (all times measured on one RTX 5070):

1. Notebook 02: build `data/pidray_yolo/`.
2. Notebook 03: the pairing file `data/synth/pairings.csv` is in git and is used as it is; `FIT_CALIBRATION` re-fits `configs/calibration.yaml` (it reproduces the tracked file).
3. Notebook 04: train the generators (`RUN_TRAINING`): `rwsc_v3` took 49.6 min, `concat_v3` 39.6 min (`rwsc_v3_g1` and `rwsc_v3_noea` 49.4 and 44.2 min). The trained weights are in the Drive bundle, so this step is optional.
4. Notebook 05: render the sets (`RENDER_FULL_SET`): `multiplicative`, `multiplicative_cal`, `rwsc_v3`, `concat_v3` (plus `rwsc`, `concat`, `rwsc_v3_g1`, `rwsc_v3_noea`, `multnoise_cal` for the other conditions). The `rwsc_v3` set took 1.9 min; re-rendered, it is byte-identical to the set the detectors were trained on.
5. Notebook 07: `run_experiment(...)` for each of the 26 runs (the notebook prints the exact call per run). Training and evaluation took 74-102 min per run (median 94 min), **40.2 GPU hours** for all 26.
6. Notebook 08: the comparison tables (they equal `runs/analysis/seeds_summary.csv` and `seeds_pairs.csv`).

## What is not in git

| path | what | where it comes from |
|---|---|---|
| `pidray/` | PIDray images and annotations | `pidray.zip` |
| `yolo26s.pt` | pretrained detector weights | `xray_tip_artifacts.zip` |
| `runs/rwsc/` | trained fusion networks (6 runs in the bundle) | `xray_tip_artifacts.zip`, or notebook 04 |
| `runs/detect/` | trained detectors, metrics, logs (26 runs, `best.pt` only) | `xray_tip_artifacts.zip`, or notebook 07 |
| `runs/analysis/` | result tables and figures | `xray_tip_artifacts.zip`; notebooks 06 and 08 recompute them into `outputs/` |
| `data/synth_samples/` | first 100 images of six synthetic sets | `xray_tip_artifacts.zip` |
| `data/pidray_yolo/` | the 3-class YOLO dataset | rebuilt by notebook 02 |
| `data/synth/<set>/` | full synthetic sets (3,000 images each) | rendered by notebook 05 |
| `outputs/` | anything the notebooks write by default | the notebooks |
| `.venv/` | the Python environment | `uv sync` |

## Troubleshooting

- **`torch.cuda.is_available()` is `False` on an NVIDIA machine.** Check the build: `uv run python -c "import torch; print(torch.__version__)"` must end in `+cu128`. If it does, update the NVIDIA driver (CUDA 12.8 support is needed). Run Python through `uv run` or the `.venv` kernel, not a system Python.
- **A CPU-only torch was installed.** This happens with a plain `pip install torch` on Windows. Run `uv sync` again (the lock file takes torch from the CUDA 12.8 index on Windows and Linux), or use the PyTorch install line in [Without uv](#without-uv).
- **VS Code does not find the kernel.** Run `uv sync` first, then choose *Select Kernel → Python Environments → .venv* in the notebook.
- **Out of GPU memory.** Lower `batch` in `configs/detector.yaml` (detector, 16) or `configs/rwsc.yaml` (fusion network, 8). Note that the results were produced with these values; another batch size is another experiment. The fusion network needs about 10.7 GB at batch 8 without bf16 (bf16 is used on CUDA automatically).
- **Hard links are not supported on the drive** (for example some network or exFAT drives): notebook 02 copies the images instead (about 7 GB), with no action needed.
- **Notebook 00 reports a missing file.** The line names the archive it comes from; extract that archive at the repository root (see [Download the data and trained models](#download-the-data-and-trained-models)). A missing `data/pidray_yolo/` is built by notebook 02.
- **"the installed xray_tip belongs to another checkout".** Run `uv sync` in the folder you are working in.
- **The app says `No module named 'tkinter'` or `_tkinter`.** Start it with `uv run python app.py` (uv's Python includes tkinter). With a system Python on Debian or Ubuntu, `sudo apt install python3-tk` adds it; with Homebrew on macOS, `brew install python-tk@3.11`.
- **The app says `couldn't connect to display` (Linux).** There is no graphical session (SSH, headless server, or `DISPLAY` not set). Run it on a desktop, use `ssh -X`, or use the notebooks.
- **The app window is larger than the screen or text is tiny.** The window adapts to the screen size at start; it can be resized freely, and the image area scales with it.

---

## What it is

### The problem and the idea

Airport and transit X-ray scanners increasingly use AI detectors to flag prohibited items. Training a detector needs thousands of X-ray images of bags **with threats inside**, each with a box around the threat. Such images are rare (real bags almost never contain threats), slow to stage and scan, and expensive to label.

**Threat image projection (TIP):** scan a threat item by itself, then insert it digitally into an X-ray image of an ordinary bag. That gives a new training image, and the label comes for free, because we know where we put the item. One scan can be reused thousands of times with different bags, positions, rotations and sizes.

It is not just copy-paste:

- **X-ray images are transmissive.** Objects are see-through: where a knife overlaps a laptop, both show and the overlap gets darker. A plain paste looks like a sticker.
- **Colour means material.** Scanners render materials in pseudo-colour (orange organic, blue metal, green mixed), and the pasted item must take on the right colours where it overlaps bag contents.
- **Scanners differ.** Our lab scanner renders items paler than the scanners PIDray was collected with, so pasted items can stand out.

So we use a learned fusion network, **RWSC-Fusion** (Duan et al., CVPR 2023), which blends the item into the bag region by region and adapts its style to the target bag, with losses that follow the physics of X-ray attenuation.

### Pipeline and data

![Pipeline: lab scans and hand-drawn masks, PIDray bags, the shared pairing file, three blending methods, synthetic images with automatic labels, the YOLO26s detector, evaluation on real PIDray test sets](assets/readme/pipeline.png)

- **Lab items:** 52 scans from our lab scanner (`data/lab/raw/`), items scanned on their own inside an empty bag; 37 scans were labelled by hand with one polygon per item, giving **44 items: 19 knives, 8 wrenches, 17 scissors** (`data/lab/`).
- **PIDray** (original release, 47,677 images, 12 classes) provides all real images, converted to our 3 classes: training 11,650 images (all train images with one of our classes plus negatives equal to 25% of them), validation 2,946 (a fixed 10% of the official train split), and the official test sets **easy 9,482, hard 3,733, hidden 5,005** images. Images with other PIDray classes stay in; those objects count as bag contents.
- **Backgrounds:** 17,191 train-split images contain none of our classes; after removing those used as real training negatives, **14,861** bags are available for synthesis, each used at most once.
- **No leakage:** validation and test images are never used for synthesis or for training the fusion network; the official test sets are used only for the final evaluation. The generator and its settings were chosen on train-split images only.

### Methods

- **Multiplicative TIP (B).** Inside the item mask, `bag × item / 255`: X-ray transmission multiplies for stacked objects (I = I₀·e^(−μh)), so white item pixels (full transmission) leave the bag unchanged.
- **Item calibration (B+).** Real PIDray metal is near-black; our scanner renders it mid-blue. The item is raised to per-class, per-channel exponents, `255·(item/255)^k`, fitted on train-split statistics (knife R/G/B 3.5 / 2.5 / 2.0, wrench 3.25 / 2.5 / 3.0, scissors 1 / 1 / 1).
- **RWSC-Fusion (C).** No official code or weights exist, so the network is implemented from the paper (`src/xray_tip/rwsc.py`): a shared encoder with edge-attention dense blocks, the region-wise style-control module, and decoders, trained unsupervised on 96,000 random (item, bag) crops of 256×256.
- **Concatenation ablation (D).** The same network with the RWSC module replaced by plain feature concatenation.
- **How our losses differ from the paper, and why.** With the paper's loss weights our network recoloured the images, so the luminance loss is weighted 30×. The first version (v2) still dithered and over-saturated the items, because its losses constrain only 7×7 local means and a scale-invariant colour correlation. The final version (**v3**) trains on calibrated items and adds a per-pixel and 3×3 luminance term, a pointwise saturation term instead of the paper's correlation, a log-gradient term derived from the paper's Eq. 3-4, and a term that keeps the bag unchanged outside the item. The v3 settings were chosen on train-split image checks only.

### Experiments

The same detector (YOLO26s, 640 px, 50 epochs, batch 16, reduced colour augmentation, JPEG-compression augmentation on all training images; `configs/detector.yaml`) is trained once per condition and seed. Only the training images change: every synthetic condition adds **the same 3,000 synthetic images** (same pairings: item, bag, rotation, scale, position; 1,000 per class) to the 11,650 real ones, and only the blending differs.

| condition | training data | seeds |
|---|---|---|
| A | real PIDray only | 0, 1, 2 |
| B | + multiplicative TIP | 0, 1, 2 |
| B+ | + calibrated multiplicative | 0, 1, 2 |
| C3 | + RWSC-Fusion v3 | 0, 1, 2 |
| D3 | + concatenation ablation v3 | 0, 1, 2 |
| C v2, D v2 | + first-version RWSC-Fusion / ablation (midterm) | 0 |
| C3-g1 (optional) | + RWSC-Fusion v3, second generator instance (generator seed 1) | 0, 1, 2 |
| E (optional) | + RWSC-Fusion v3 without edge attention | 0, 1, 2 |
| F (optional) | + calibrated multiplicative with the bag's fine-scale noise put back | 0, 1, 2 |

### Results

mAP50-95 on the real PIDray test sets, mean ± sample standard deviation over three detector seeds (one seed for C v2 and D v2). Generated from `runs/analysis/seeds_summary.csv`; notebook 08 recomputes that file from the run directories.

**All classes**

| condition | test_easy | test_hard | test_hidden |
|---|---|---|---|
| A: real only | 0.704 ± 0.010 | 0.753 ± 0.003 | 0.609 ± 0.018 |
| B: + multiplicative TIP | 0.767 ± 0.013 | 0.775 ± 0.005 | 0.627 ± 0.017 |
| B+: + calibrated multiplicative | 0.752 ± 0.005 | 0.770 ± 0.004 | 0.612 ± 0.011 |
| C3: + RWSC-Fusion v3 | 0.769 ± 0.009 | 0.777 ± 0.006 | 0.618 ± 0.007 |
| D3: + concat ablation v3 | 0.751 ± 0.010 | 0.768 ± 0.007 | 0.611 ± 0.005 |
| C3-g1: RWSC-Fusion v3, second generator | 0.757 ± 0.004 | 0.774 ± 0.005 | 0.616 ± 0.006 |
| E: C3 without edge attention | 0.756 ± 0.003 | 0.771 ± 0.003 | 0.611 ± 0.012 |
| F: noise-matched calibrated multiplicative | 0.763 ± 0.019 | 0.774 ± 0.004 | 0.614 ± 0.023 |
| C v2: RWSC-Fusion, first version | 0.731 | 0.760 | 0.599 |
| D v2: concat, first version | 0.752 | 0.776 | 0.611 |

**Knives** (the weakest class)

| condition | test_easy | test_hard | test_hidden |
|---|---|---|---|
| A: real only | 0.308 ± 0.029 | 0.534 ± 0.005 | 0.322 ± 0.036 |
| B: + multiplicative TIP | 0.490 ± 0.029 | 0.575 ± 0.014 | 0.356 ± 0.031 |
| B+: + calibrated multiplicative | 0.443 ± 0.026 | 0.561 ± 0.010 | 0.342 ± 0.027 |
| C3: + RWSC-Fusion v3 | 0.489 ± 0.021 | 0.580 ± 0.015 | 0.348 ± 0.011 |
| D3: + concat ablation v3 | 0.437 ± 0.035 | 0.555 ± 0.021 | 0.335 ± 0.019 |
| C3-g1: RWSC-Fusion v3, second generator | 0.468 ± 0.027 | 0.573 ± 0.021 | 0.332 ± 0.008 |
| E: C3 without edge attention | 0.462 ± 0.014 | 0.569 ± 0.005 | 0.326 ± 0.027 |
| F: noise-matched calibrated multiplicative | 0.479 ± 0.055 | 0.576 ± 0.008 | 0.330 ± 0.034 |
| C v2: RWSC-Fusion, first version | 0.384 | 0.538 | 0.319 |
| D v2: concat, first version | 0.421 | 0.580 | 0.335 |

![mAP50-95 per test set and class: mean over seeds, seed range as whiskers, each seed as a dot](assets/readme/seeds_mAP50-95.png)

**Reading rule.** A difference between two conditions is called *supported* only if their three-seed ranges (minimum to maximum) do not overlap; otherwise it is *inconclusive*. With three seeds, two identical conditions give non-overlapping ranges by chance in 10% of comparisons, so one supported cell is weak evidence.

What the comparison shows:

- **Synthetic data helps on test_easy and test_hard:** supported for every synthetic condition against A, overall and for knives on test_easy. Knife mAP50-95 on test_easy rises from 0.31 (A) to 0.49 (B and C3). On test_hidden nothing is conclusive.
- **The final RWSC-Fusion (C3) ties the simple multiplicative composite (B):** no cell is supported either way. The first version (C v2) was clearly below B; its dotted, over-saturated items are gone in v3.
- **Calibrating the item to PIDray's style (B+) does not help,** and costs knife accuracy on test_easy (supported). The real knives of test_easy turn out to be much paler than the train knives the calibration was fitted on (a reporting-only analysis, notebook 08).
- **Neither the network nor the RWSC module is shown to improve detection.** The first C3 generator is above B+ and D3 on test_easy without overlap, but a second instance of the same generator (C3-g1: 0.757 ± 0.004) is not distinguishable from B+ or D3. The lead was within generator-to-generator variation and is not claimed.
- **What the RWSC module does improve is the image:** it keeps the bag unchanged outside the item better than concatenation.

Synthesis quality (`runs/analysis/`, notebook 06):

| measure | B | B+ | C v2 | D v2 | C3 | D3 | file |
|---|---|---|---|---|---|---|---|
| FID of item crops against real PIDray crops (real-vs-real reference: 13.93) | 22.69 | 23.00 | 23.60 | 24.69 | 22.97 | 23.04 | `fid_kid_v3.csv` |
| KID × 1000 (real-vs-real: 0.00) | 3.84 | 4.46 | 4.72 | 6.35 | 4.46 | 4.52 | `fid_kid_v3.csv` |
| background MAE outside the item (grey levels) | | | 6.11 | 12.18 | 2.02 | 3.01 | `background_preservation_v3.csv` |
| background PSNR / SSIM outside the item | | | 28.54 dB / 0.828 | 21.30 dB / 0.754 | 37.17 dB / 0.988 | 34.33 dB / 0.976 | `background_preservation_v3.csv` |
| Q^AB/F edge preservation (all classes) | 0.803 | 0.775 | 0.739 | 0.757 | 0.778 | 0.776 | `fusion_metrics_by_set.csv` |

The paper reports a background MAE of 1.94 and a PSNR of 39.1 dB for its model; our C3 reaches 2.02 and 37.2 dB.

### Limitations

- **Few physical items:** 44 items from a small number of physical objects (8 wrench items); the synthetic data cannot show designs we did not scan.
- **JPEG-only lab scans:** the lab scanner exports only JPEG; masks are feathered and every training image gets JPEG-compression augmentation so the detector cannot use compression as a cue.
- **Scanner style gap:** our scanner renders items differently from PIDray's scanners; the per-class calibration narrows the gap for knives and wrenches but cannot match scissors or wrench saturation.
- **Reimplementation:** RWSC-Fusion is implemented from the paper without official code; our losses deviate from the paper (see Methods).
- **One GPU, one machine:** all training runs used one RTX 5070 on Windows 11. The setup, the demo and the data notebooks were also run under Linux (WSL2) on the same machine; macOS was not tested.
- **Three seeds and generator-to-generator variation:** the reading rule is coarse, and two instances of the same generator differ by about as much as the conditions do.
- **Validation is random by image** and therefore optimistic; it was used only to choose each run's best epoch.

### Repository layout

```
README.md                  this file
app.py                     the desktop app: method, bag and item -> result (the main way to test the project)
AGENTS.md, CLAUDE.md       setup instructions for AI coding agents
pyproject.toml, uv.lock    the package and its locked dependencies (Windows, Linux, macOS)
.python-version            Python 3.11
configs/                   detector.yaml, synthesis.yaml, rwsc.yaml (v3), rwsc_v2.yaml, calibration.yaml, final_runs.yaml
src/xray_tip/              the library: paths, lab, pidray, synthesis, rwsc, detector, quality, checks, display
notebooks/                 the ten notebooks 00-09
data/lab/raw/              the 52 raw lab scans (read-only)
data/lab/manual/           copies of the 37 usable scans and their hand-drawn polygons (labelme JSON)
data/lab/                  masks/, cutouts/, cutout_masks/, overlays/, instances.csv, manifest.csv, manual_filename_map.csv
data/synth/                pairings.csv (the 3,000 rows every set renders), pairings_v1_flipbug.csv (first version)
assets/readme/             the images of this README
report/final_report.pdf    the final report
```

### Reproducibility

- **Seeds and settings:** every random choice is seeded, and every setting is in `configs/`: the PIDray split (seed 0), the pairing file (seed 0; the file itself is in git), the fusion-network training (seed 0, and 1 for C3-g1), the detector (seeds 0, 1, 2; `deterministic: true`).
- **Hardware:** one NVIDIA RTX 5070 (12 GB), Windows 11.
- **Software:** Python 3.11.18; torch 2.11.0+cu128, torchvision 0.26.0+cu128, ultralytics 8.4.175, albumentations 2.0.8, opencv-python 5.0.0.93, numpy 2.4.6, pandas 3.0.6, scipy 1.17.1 (all pinned in `uv.lock`).
- **What is deterministic (checked for this release):** the lab library rebuilds byte for byte; the PIDray conversion gives identical labels and splits; rendering the pairing file gives byte-identical images and labels for the multiplicative sets and, on the same GPU, for the networks; recomputing the comparison tables gives exactly `runs/analysis/seeds_summary.csv` and `seeds_pairs.csv`; recomputing the quality table gives `synth_quality_v3.csv`.
- **What is not:** a network's output on another device (CPU, Apple MPS, another GPU) can differ by a grey level. The detectors were not retrained for this release; the three detector seeds of one condition differ by up to 0.044 mAP50-95 (condition F on test_hidden), which is why every main condition was run with three seeds.
- Every detector run directory records its exact configuration, data, package versions and git commit (`snapshot/`).

### The full report

[`report/final_report.pdf`](report/final_report.pdf): the 8-page final report (IEEE two-column) with the method, all experiments and the discussion.

### Project history

The branch **`team-docs`** of this repository keeps the full working history: the decision, limitation and progress logs (the D- and L- numbers in code comments and notebooks refer to them), written summaries, every report and slide figure, the midterm report, all slide decks, and the original 28 scripts and notebooks from which these notebooks were made.

### References

- L. Duan, M. Wu, L. Mao, J. Yin, J. Xiong, X. Li. RWSC-Fusion: Region-Wise Style-Controlled Fusion Network for the Prohibited X-Ray Security Image Synthesis. CVPR 2023, pp. 22398-22407. [CVPR open access](https://openaccess.thecvf.com/content/CVPR2023/html/Duan_RWSC-Fusion_Region-Wise_Style-Controlled_Fusion_Network_for_the_Prohibited_X-Ray_Security_CVPR_2023_paper.html)
- B. Ma, T. Jia, H. Wang, D. Chen. Meta-TIP: An Unsupervised End-to-End Fusion Network for Multi-Dataset Style-Adaptive Threat Image Projection. IEEE Transactions on Image Processing, vol. 34, pp. 8317-8331, 2025. [doi:10.1109/TIP.2025.3609135](https://doi.org/10.1109/TIP.2025.3609135)
- L. Zhang, L. Jiang, R. Ji, H. Fan. PIDray: A Large-Scale X-ray Benchmark for Real-World Prohibited Item Detection. International Journal of Computer Vision, 2023. [doi:10.1007/s11263-023-01855-1](https://doi.org/10.1007/s11263-023-01855-1)
- Ultralytics YOLO. <https://github.com/ultralytics/ultralytics>

### Team and course

Mohammad Mohammad, Osama Hussein, Damjan Veljanoski. COSC 635 (Deep Learning System Design), Fall 2026, Project 3.

### License

Copyright (C) 2026 Mohammad Mohammad, Osama Hussein, Damjan Veljanoski.

The code in this repository is licensed under the **GNU Affero General Public License v3.0** ([`LICENSE`](LICENSE)). The detector is built on Ultralytics YOLO, which is itself AGPL-3.0.

Files derived from PIDray are not covered by that licence and stay under the PIDray authors' terms (academic, non-commercial use). These are the trained fusion networks and detectors, the synthetic images (`data/synth_samples/`), and every figure that shows a PIDray bag, including `assets/readme/method_comparison.jpg` and `assets/readme/demo_techniques.jpg`. The PIDray dataset itself belongs to its authors (see [Download the data and trained models](#download-the-data-and-trained-models)).
