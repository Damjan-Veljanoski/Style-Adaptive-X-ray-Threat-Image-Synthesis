# Setup instructions for coding agents

These instructions are for an AI coding agent (Claude Code, Codex, Cursor, Copilot and similar) asked to **set this project up** on the user's computer. The goal is reached when this command prints `READY`:

```
uv run python app.py --check
```

and the user can then start the app with `uv run python app.py` (the main way to test the project; see the README section "Run the app").

Run every command from the repository root (the folder that holds `README.md` and `pyproject.toml`). Use the commands for the user's operating system: PowerShell on Windows, zsh on macOS, bash on Linux.

## Rules

- **Do not change tracked files** (code, notebooks, configs, `data/lab/`, `data/synth/pairings.csv`) and do not commit anything. Setup only adds ignored folders: `.venv/`, `pidray/`, `runs/`, `data/pidray_yolo/`, `data/synth_samples/`, `outputs/`, `yolo26s.pt`.
- **Do not train or render full sets.** Nothing in setup needs a GPU or takes longer than a few minutes, apart from the 13 GB download.
- **Ask the user before** deleting the zip files, installing system packages, or running anything as administrator / with `sudo`.
- If a step fails, stop and report the exact error and the README's matching Troubleshooting entry; do not work around it by editing project files.

## Steps

### 1. Check the prerequisites

- **Git** and **uv** must be on the PATH: `git --version`, `uv --version`. If uv is missing, install it (no administrator rights needed), then open a new shell or use the full path it prints:
  - Windows: `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`
  - macOS / Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- **Disk space:** about 27 GB free during setup (13 GB after the zip files are deleted). Windows: `Get-PSDrive -PSProvider FileSystem`; macOS / Linux: `df -h .`
- **WSL2:** the repository must be on the Linux file system (for example `~/`), not under `/mnt/c` (much too slow for 47,000 images).

### 2. Install the Python environment

```
uv sync
```

This installs Python 3.11 and every package pinned in `uv.lock` (the CUDA 12.8 build of PyTorch on Windows and Linux, the default build on macOS). Check it:

```
uv run python -c "import torch, xray_tip; from xray_tip.paths import pick_device; print(torch.__version__, pick_device())"
```

`cpu` is fine: the app and the notebooks run without a GPU.

### 3. Get the two data files

Two files from the public Google Drive folder **rwsc**: <https://drive.google.com/drive/folders/1e0Y8jLstm2m9PeiZoF5zKk0l12A0lyI8?usp=sharing>

| file | size | SHA-256 |
|---|---|---|
| `pidray.zip` | 11,650,583,317 bytes | `b8e460a4d0726699c5c48dedd1cd07278537cf3bfb4f06b2298398e2fd141022` |
| `xray_tip_artifacts.zip` | 1,351,992,159 bytes | `91b4c7d96a38d486c16d96c2ef4d25f738c4a7bbb95f1f511eba88f9942e3f14` |

First look for them: they may already be in the repository root or in the user's Downloads folder (if so, ask before moving them into the repository root). If they are not there, **ask the user to download both files in their browser** into the repository root (Google Drive shows a "can't scan for viruses" page for large files, which a browser handles). Only if the user prefers that you download them, you may try `uvx gdown --folder <folder URL>` *(not tested by the team; if it fails or stops early, ask the user to download in the browser)*.

Check the downloads against the table (a mismatch means an incomplete download: download again):

- Windows: `Get-FileHash pidray.zip, xray_tip_artifacts.zip -Algorithm SHA256`
- macOS: `shasum -a 256 pidray.zip xray_tip_artifacts.zip`
- Linux: `sha256sum pidray.zip xray_tip_artifacts.zip`

### 4. Extract both files in the repository root

The paths inside the archives start at the repository root, so extract in place (do not create a sub-folder):

- Windows (built-in `tar`; do not use `Expand-Archive`, it is very slow): `tar -xf pidray.zip` then `tar -xf xray_tip_artifacts.zip`
- macOS / Linux: `unzip -q pidray.zip && unzip -q xray_tip_artifacts.zip`, or without unzip: `python3 -m zipfile -e pidray.zip .` and `python3 -m zipfile -e xray_tip_artifacts.zip .`

Afterwards these exist: `pidray/train/`, `pidray/annotations/`, `runs/rwsc/rwsc_v3/weights/last.pt`, `runs/detect/`, `yolo26s.pt`. On Windows, if extraction fails with long file names, tell the user; enabling long paths needs an administrator (README, Setup, Windows).

### 5. Build the YOLO version of PIDray (notebook 02, under 1 minute)

```
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/02_pidray_dataset.ipynb
```

This writes `data/pidray_yolo/` (hard links, almost no extra space). The notebook's saved outputs change, which is expected; leave them uncommitted.

Optionally run the full file check (notebook 00); its last table lists anything still missing:

```
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/00_setup_and_data_check.ipynb
```

### 6. Verify, then hand over

```
uv run python app.py --check
```

It renders one image with every method without opening a window and ends with `READY`. The first run takes about 30 s more (it caches the size distribution of the real PIDray boxes in `outputs/app/`). If it prints `NOT READY`, the line says which step to redo.

Then tell the user:

- start the app with **`uv run python app.py`** (needs a desktop session; on Linux over SSH or headless there is no window, use the notebooks instead);
- the notebooks are opened with `uv run jupyter lab` (start with `notebooks/00_setup_and_data_check.ipynb`);
- the zip files can be deleted now to free 13 GB (ask before deleting them yourself).

If the user wants you to start the app, run `uv run python app.py` in the background: it opens a window and keeps running until the user closes it.

## Troubleshooting

- `torch.cuda.is_available()` is `False` on an NVIDIA machine: the torch version must end in `+cu128`; if it does, the NVIDIA driver is too old for CUDA 12.8. Not needed for the app (it runs on the CPU).
- `the installed xray_tip belongs to another checkout`: run `uv sync` in this folder.
- `No module named 'tkinter'`: run the app through `uv run` (uv's Python includes tkinter), not a system Python.
- `couldn't connect to display` (Linux): no graphical session; `app.py --check` still works, the window needs a desktop.
- More in the README section "Troubleshooting".
