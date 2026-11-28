# Agent brief: clean the repository for submission

Written 2026-11-28. Final deliverables are due **2026-12-01**. Hand this file to a coding agent working in this repository on the original Windows machine (the one that holds `pidray/`, `runs/` and `data/synth/`).

You are a cleaning agent. You prepare this repository for submission as the "software package in a GitHub format" of a course project. The engineering fixes (portable paths, device selection, shared functions in the library) and the Google Drive archives are **already done** (section 3.3). Your work has five parts:

1. Organize everything that exists today and preserve it on a branch called `team-docs`.
2. On `main`, reduce the repository to a minimal, clean release: library code, configs, lab data, new notebooks, README, lock file, final report.
3. Replace all current notebooks and all scripts with ten new, organized notebooks. The last one is an interactive demo of the pipeline.
4. Make the project installable with `uv` (`pyproject.toml` + `uv.lock`) on Windows, macOS and Linux.
5. Write a README that starts with how to run the project and tells users to download the data from Google Drive and where to put it.

Work autonomously through the phases in order. Do not stop to ask whether to continue. Section 12 lists the few things that need the user; use the placeholders given there and report them at the end.

---

## 1. Read first

- `AGENTS.md` and `docs/project_overview.md` (what the project is, results, fixed facts).
- `docs/decisions.md` (D-001 to D-029; D-026 to D-029 are this cleanup) and `docs/limitations.md` (L-001 to L-024; L-023 and L-024 are the portability fixes).
- The last entry of `docs/progress.md` (2026-11-28, "Code release prepared"): what was already done and checked.
- `summaries/03_code_and_scripts.md`, `summaries/11_reproduce.md` (every script, every command, run times).
- `scripts/make_team_notebooks.py` and `scripts/make_demo_notebooks.py`: they hold the explanatory text and the demo code of the current notebooks. Reuse that text in the new notebooks.
- The Project 3 section of `docs/ECCE735_Course_Projects_Fall-2026.docx`. Its deliverables list is: technical report, complete source code, environment/configuration files, preprocessing and training scripts, trained model checkpoints, synthetic-image samples, quantitative synthesis results, ablation results, downstream detection evaluation, and reproducible inference/generation instructions. The cleaned repository plus the Drive bundle must cover every item.

## 2. Decisions the user made on 2026-11-28

Settled and already logged in `docs/decisions.md`. Do not log them again.

| D-entry | Decision |
|---|---|
| D-026 | **Code layout:** keep `src/xray_tip/` as the importable library. Delete `scripts/`. Every pipeline script's logic moves into new numbered notebooks. Environment through `pyproject.toml` + `uv.lock`. |
| D-027 | **Google Drive bundle:** two archives in one Drive folder (section 5.3). Built, verified and uploaded. |
| D-028 | **History:** first organize everything and commit it on a new branch `team-docs`. Then make `main` minimal: README, code, configs, notebooks, lab data, final report. Logs, summaries, figures, slides and agent files leave `main` and stay on `team-docs`. |
| D-029 | **Raw scans:** rename `Data Aug Project/` to `data/lab/raw/` with `git mv`. This lifts the "never rename" rule of `AGENTS.md` for this one move. File contents stay untouched. |

The user also asked for: all current notebooks removed; a demo notebook at the end that walks through selecting an item, selecting a background, resizing and placement, and lets the user select the augmentation technique and see the output; a comprehensive README that shows how to run the project first and describes it second; setup instructions for Windows, macOS and Linux; a `uv.lock` or similar; and a README section that tells users to download a folder from a Google Drive link and where to put it.

## 3. State of the repository (2026-11-28)

### 3.1 Tracked files

Branch `main`. The last commit when this brief was written is `c08a795` ("Add final presentation and final report"), one commit ahead of `origin/main`. On top of it there is the preparation work of section 3.3: committed if `git status` is clean, otherwise still in the working tree (Phase 0 tells you what to do). Remote `origin` is a teammate's GitHub repository. About 930 tracked files.

| Path | Contents |
|---|---|
| `src/xray_tip/` | `pidray.py`, `synthesis.py`, `rwsc.py`, `detector.py`, `paths.py` (new), `quality.py` (new), `lab_masks.py` (unused since D-016) |
| `scripts/` | 27 Python scripts and one Node.js script (list in section 7.2) |
| `configs/` | `detector.yaml`, `synthesis.yaml`, `rwsc.yaml` (v3), `rwsc_v2.yaml`, `calibration.yaml`, `final_runs.yaml` |
| `notebooks/` | `team/` (15 generated notebooks, no outputs), `demo/` (7 generated notebooks with outputs), `exp_A_real_only.ipynb` (3.4 MB with outputs) |
| `Data Aug Project/` | 52 raw lab JPEGs and one JSON (1.5 MB) |
| `data/lab/` | `manual/` (37 JPEG + 37 labelme JSON, hand-drawn), `masks/`, `cutouts/`, `cutout_masks/` (44 PNG each), `overlays/` (38), `instances.csv`, `manifest.csv`, `manual_filename_map.csv` |
| `data/synth/` | `pairings.csv` (3,000 rows), `pairings_v1_flipbug.csv`; backgrounds stored as `pidray/train/<file>` |
| `docs/` | logs (`decisions.md`, `limitations.md`, `progress.md`), `project_overview.md`, `week1-3.md`, `final_push_agent_brief.md`, `Project_3_Discussion_Summary.md`, this file, 3 paper PDFs, the course brief docx |
| `docs/report/` | **`final_report.pdf` (8 pages) and `final_report.docx`**, `midterm_report.docx`, `.pdf`, `midterm_report_draft.md` |
| `docs/presentation/` | **`xray_tip_final_presentation.pptx`** (18 slides) and the three midterm decks |
| `summaries/` | 12 markdown files, `README.md`, `results/` |
| `report_assets/` | 518 figures and tables in `01_pipeline/` to `11_final_presentation/` |
| root | `AGENTS.md`, `CLAUDE.md`, `environment.yml`, `.gitignore` |

The final report, the final deck, `report_assets/11_final_presentation/` and their three generators (`scripts/make_final_report.py`, `make_final_presentation_figures.py`, `make_final_presentation.js`) were added in `c08a795` (D-025). The final deck is built with Node.js and `pptxgenjs`; `.gitignore` has `node_modules/` and `package-lock.json` for it.

### 3.2 Git-ignored, present on this machine only

| Path | Size | Contents |
|---|---|---|
| `pidray/` | 11 GB | Original PIDray release: `annotations/` (4 JSON), `train/`, `easy/`, `hard/`, `hidden/` |
| `data/pidray_yolo/` | 7 GB apparent | Generated 3-class YOLO dataset. Hard links into `pidray/`. Rebuilt in about 20 s |
| `data/synth/*/` | 14 GB | 17 rendered sets of 3,000 images (about 1 GB each) plus small notebook demo sets and backups |
| `runs/detect/` | 2.0 GB | 30 detector runs, each with `weights/best.pt` and `last.pt` (20 MB each) |
| `runs/rwsc/` | 187 MB | 27 generator runs, each with `weights/last.pt` (2.7 MB) |
| `runs/analysis/`, `analysis_v1/`, `joblogs/`, `logs/`, `notebooks*/` | 31 MB, 1 MB, 131 MB, 20 MB, 10 MB | Result tables and figures, job logs, notebook scratch output |
| `yolo26s.pt` | 20 MB | Pretrained detector weights |
| `drive_bundle/` | 13 GB | The two archives uploaded to Google Drive, their manifests and checksums (hidden through `.git/info/exclude`) |
| `video/` | 18 GB | Explainer video sources and renders |
| `.env` | | One API key for the video narration. Never committed (checked). Never commit or print it |
| `.claude/` | | Agent worktrees. Excluded through `.git/info/exclude` |

### 3.3 Already done on 2026-11-28: do not redo

These were done and checked before you start (details and evidence in `docs/progress.md`, 2026-11-28, and L-023, L-024). Build on them; do not reimplement them.

| What | How |
|---|---|
| **Portable paths** | `src/xray_tip/paths.py`: `ROOT`, `to_repo_path` (used when writing), `from_repo_path` (used when reading). The background column of both pairing files is repo-relative. `synthesis.load_pairings` returns absolute paths for this machine, `save_pairings` writes relative ones. `pidray.build_yolo_dataset` writes `backgrounds_train.txt` with relative paths. Rendering writes a relative background in `meta.csv`. Absolute paths in files written earlier are still read |
| **Device selection** | `paths.pick_device()` returns `cuda`, `mps` or `cpu`; `paths.yolo_device()` gives the Ultralytics form (`0`, `"mps"`, `"cpu"`). Used by `rwsc.Fuser`, `detector.train` / `evaluate` / `error_gallery` (new optional `device` argument), `scripts/train_rwsc.py` (bf16 autocast on CUDA only), `analyze_synthesis.py`, `eval_rwsc_colour.py`. `detector.check_cuda()` is unchanged: it is the guard before full training |
| **Shared functions in the library** | `synthesis.background_pool` (was in `scripts/make_synthetic.py`); `quality.hsv_stats` and `quality.hf_energy` (were in `scripts/check_synth_quality.py`). No pipeline script imports another pipeline script any more |
| **Junk** | The seven tracked `.DS_Store` files are removed and `.DS_Store` is in `.gitignore` |
| **Team notebooks** | Regenerated from the changed code with `python scripts/make_team_notebooks.py`. The coverage check skips the two document generators of D-025 (`DOCUMENT_GENERATORS` in `scripts/nbgen.py`) |
| **Drive archives** | Built, verified, uploaded (section 5.3) |
| **Logs** | D-026 to D-029, L-023, L-024 and a progress entry are written |

Checked on this machine: the first 50 pairings rendered again with four methods are byte-identical to the existing sets; the quality and colour tables, the PIDray conversion and the first training iteration reproduce the saved values exactly; the fusion network runs on the CPU in 0.24 s per image, within 1 grey level of the GPU. Not tested: Apple MPS, Linux, detector training without a GPU.

### 3.4 What is still wrong and is yours to fix

1. **Environment is Windows and CUDA only.** `environment.yml` pins `torch==2.11.0+cu128`. `scipy` (used by `analyze_synthesis.py`) and `pillow` (used by `knife_confusion.py`) are not listed; they arrive as indirect dependencies. There is no `pyproject.toml` and no lock file.
2. **Every script and notebook adds `src/` to `sys.path` by hand.**
3. **No README and no LICENSE** at the repository root.
4. **Scripts and generated notebooks are still the way to run things.** They become ten notebooks (section 7).
5. **Absolute paths of this machine remain in files that leave `main` anyway**: `AGENTS.md`, `docs/final_push_agent_brief.md`, `summaries/03_code_and_scripts.md`, this file, and the saved outputs of `notebooks/demo/` and `notebooks/exp_A_real_only.ipynb`.

A second worktree exists: `.claude/worktrees/final-deliverables` (branch `worktree-final-deliverables`, locked, at `c08a795`, clean). Its work is already on `main`. Leave the worktree and its branch alone and mention them in your final report.

## 4. Rules

**Never lose data.**

- This cleanup changes what git tracks. It does not delete git-ignored data from disk. Do not delete, move or overwrite anything in `pidray/`, `runs/`, `data/synth/*/`, `data/pidray_yolo/`, `drive_bundle/`, `video/` or `.env`. You may read them and copy from them.
- Never change the content of a raw scan or of a file in `data/lab/manual/`. Moving with `git mv` is allowed only for the raw scan folder (D-029).
- Do not push, do not force anything, do not rewrite history, do not delete branches, do not touch the `final-deliverables` worktree. All commits stay local. The user pushes.
- Before the first change, create the local tag `pre-cleanup-2026-11-28` (Phase 0).

**Never change results.**

- Do not retrain any model and do not regenerate the pairing file. Training took about 97 min per detector run and there are 26 final runs.
- Fixed project facts in `AGENTS.md` still hold (classes, splits, detector settings, D-005 leakage rule, D-006 fairness rule).
- Refactoring must not change outputs. Section 10 gives the regression checks.
- Never invent a number, a file or a test result. Every number in the README comes from a file under `runs/analysis/` or a run directory, and the README names that file. If something was not run (for example the macOS setup), the README says it was not run.

**Privacy.**

- No absolute path, user name, e-mail address, student ID or API key in any tracked file on `main`. `scripts/make_midterm_report.py` holds the authors' names and student IDs: names may go in the README, IDs may not.

**Logging duty.**

- The logging rules of `AGENTS.md` apply during Phase 1 (on `team-docs`). After Phase 1 the logs no longer exist on `main`, so the duty ends there. If you hit a limitation or make a decision during Phases 2 to 6, add it to the logs on `team-docs` in the final step of Phase 6.

**Python to use.** Until the `uv` environment exists: `C:\Users\mepix\anaconda3\envs\xray-tip\python.exe`. After Phase 2: `uv run ...`.

## 5. Target state

### 5.1 Branch `team-docs`: everything, organized

Nothing is deleted. Target layout:

```
AGENTS.md, CLAUDE.md, README.md (short: "archive branch, see main"), environment.yml, .gitignore
configs/
src/xray_tip/
scripts/                              all 28 scripts, paths updated
notebooks/team/, notebooks/demo/, notebooks/exp_A_real_only.ipynb
data/lab/raw/                         was "Data Aug Project/"
data/lab/manual/ masks/ cutouts/ cutout_masks/ overlays/ *.csv
data/synth/pairings.csv, pairings_v1_flipbug.csv
docs/
  project_overview.md, decisions.md, limitations.md, progress.md      (stay where they are)
  plans/        week1.md, week2.md, week3.md, final_push_agent_brief.md,
                Project_3_Discussion_Summary.md, repo_cleanup_agent_prompt.md
  summaries/    was /summaries
  figures/      was /report_assets
  report/       final report and midterm report (docx, pdf, draft)
  presentation/ final deck and the three midterm decks
  references/   the three paper PDFs and the course brief
```

An equivalent layout is acceptable if you have a concrete reason; record the reason in a D-entry.

### 5.2 Branch `main`: minimal release

```
README.md
LICENSE                               only if the user has chosen one (section 12)
pyproject.toml
uv.lock
.python-version
.gitignore
configs/                              the six YAML files
src/xray_tip/                         library (section 7.1)
notebooks/                            ten notebooks 00 to 09 (section 7.3)
data/lab/raw/                         52 raw scans
data/lab/manual/                      hand-drawn labels
data/lab/masks/ cutouts/ cutout_masks/ overlays/ instances.csv manifest.csv manual_filename_map.csv
data/synth/pairings.csv, pairings_v1_flipbug.csv
assets/readme/                        at most six images used by the README, under 3 MB in total
report/final_report.pdf               moved from docs/report/ with git mv (0.9 MB)
```

Not on `main`: `scripts/`, the old notebooks, `docs/` (including the midterm report, the `.docx` of the final report and all slide decks), `summaries/`, `report_assets/`, `AGENTS.md`, `CLAUDE.md`, `environment.yml`, `src/xray_tip/lab_masks.py`.

`assets/readme/` is a small exception to "no figures on main": a README without a pipeline figure and a method comparison is hard to read. Copy the images from `docs/figures/` (`01_pipeline/pipeline_diagram.png`, `10_final/synthesis_side_by_side_all_methods.jpg`, `10_final/seeds_mAP50-95_all.png`, and at most three more; `11_final_presentation/then_vs_now_grid.jpg` is a good candidate). Downscale if needed.

### 5.3 Google Drive bundle

**Built and verified on 2026-11-28 and uploaded by the user. Do not rebuild, modify or delete the archives.**

- Drive folder name: **rwsc**
- Drive folder link (use exactly this in the README): <https://drive.google.com/drive/folders/1e0Y8jLstm2m9PeiZoF5zKk0l12A0lyI8?usp=sharing>
- Local copies: `drive_bundle/` (hidden from git through `.git/info/exclude`), next to `SHA256SUMS.txt` and one `MANIFEST_<archive>.tsv` per archive (size and path of every member).

| Archive | Size | Files | SHA-256 |
|---|---|---|---|
| `pidray.zip` | 11,650,583,317 bytes (11.65 GB) | 47,681 (47,677 PNG + 4 JSON) | `b8e460a4d0726699c5c48dedd1cd07278537cf3bfb4f06b2298398e2fd141022` |
| `xray_tip_artifacts.zip` | 1,351,992,159 bytes (1.35 GB; 1.62 GB extracted) | 4,141 | `91b4c7d96a38d486c16d96c2ef4d25f738c4a7bbb95f1f511eba88f9942e3f14` |

Paths inside each archive are relative to the repository root, so extracting at the root puts every file in place. Both were checked member by member against their manifests (names, sizes, CRC), and both open with `unzip` and with the `tar` that ships with Windows. `pidray.zip` is a ZIP64 file: the README must give extraction commands that handle it (`tar -xf` on Windows, `unzip` on macOS and Linux) and must not suggest PowerShell `Expand-Archive`, which is very slow on 47,000 files. You cannot open the Drive folder yourself; do not claim in the README that you tested the download, only the extraction of the local copies.

**`pidray.zip`**: `pidray/annotations/`, `pidray/train/`, `pidray/easy/`, `pidray/hard/`, `pidray/hidden/`, stored without compression.

**`xray_tip_artifacts.zip`**:

| Path | What | Why |
|---|---|---|
| `yolo26s.pt` | Pretrained detector weights | Exact starting weights for training |
| `runs/rwsc/rwsc_v3/`, `concat_v3/` | Final generators C3 and D3: `weights/last.pt`, `config.yaml`, `calibration.yaml`, `losses.csv`, `samples/`, `timings.json`, `status.txt` | Trained checkpoints; demo and rendering |
| `runs/rwsc/rwsc/`, `concat/` | First-version generators (C v2, D v2) | Historical results in the README |
| `runs/rwsc/rwsc_v3_g1/`, `rwsc_v3_noea/` | Second generator instance, no-edge-attention ablation | Optional conditions |
| `runs/detect/<run>/` for the 26 runs in `configs/final_runs.yaml` | Everything in the run directory except `weights/last.pt` | Trained detectors, metrics, logs, error galleries |
| `runs/analysis/` | All result tables and figures (185 files) | Quantitative synthesis results, ablations, detection comparison |
| `data/synth_samples/<set>/` for `multiplicative`, `multiplicative_cal`, `rwsc_v3`, `concat_v3`, `rwsc`, `concat` | The first 100 images, their labels and the matching `meta.csv` rows of each set | Synthetic-image samples without the 1 GB sets |

The 26 runs: `expA_real_only`, `expB_multiplicative`, `expBp_multcal`, `expC_rwsc_v3`, `expD_concat_v3`, each with `_s1` and `_s2`; `expC_rwsc`, `expD_concat`; `expC_rwsc_v3_g1`, `expE_rwsc_v3_noea`, `expF_multnoise_cal`, each with `_s1` and `_s2`.

Not in the bundle on purpose: `data/pidray_yolo/` (rebuilt by notebook 02), the full synthetic sets (re-rendered by notebook 05), `runs/detect/*_v1`, `*_smoke`, `*_failed_launch`, loss-test and adversarial generator runs (`t_*`, `t3*`, `adv*`, `nb_smoke*`), `runs/joblogs/`, `runs/logs/`, `runs/notebooks*/`, `runs/analysis_v1/`, `video/`.

Facts about the archive that the notebooks and README must match:

- `data/synth_samples/<set>/` holds `images/` and `labels/` for `syn_00000` to `syn_00099`, a `meta.csv` with those 100 rows, and `calibration.yaml` for the calibrated sets. The `background` column is repo-relative. There is no `data.yaml` in a sample set.
- Each detector run has `weights/best.pt` and no `last.pt`. `runs/detect/expA_real_only/` has no `status.txt` (it was run from the old notebook before status files existed); every other run has `status.txt` = `done`. Code that checks run status must accept this.
- Run snapshots (`args.yaml`, `snapshot/`, logs) record absolute paths of the original machine. Leave them as they are: they are run records. The README says so in one sentence.

## 6. Phases

### Phase 0: preflight

1. `git switch main`. Run `git status`.
   - If it is clean apart from this file, the preparation of section 3.3 is already committed.
   - If it shows the preparation changes (deleted `.DS_Store` files; modified `data/synth/pairings*.csv`, `src/xray_tip/*.py`, several `scripts/*.py`, `notebooks/team/*.ipynb`, `AGENTS.md`, `.gitignore`, the three logs; new `src/xray_tip/paths.py`, `quality.py` and this file), commit all of them on `main` first, including this file: "Portable paths, device selection, shared functions in the library; log the code-release decisions". Anything else in the working tree that you cannot explain: stop and ask the user.
2. `git tag pre-cleanup-2026-11-28`.
3. Record `git ls-tree -r HEAD` (blob hashes) to a file in your scratch directory. You need it for the "nothing lost" check.

### Phase 1: organize everything, on `team-docs`

1. `git switch -c team-docs`.
2. `git mv "Data Aug Project" data/lab/raw`.
3. `git mv summaries docs/summaries` and `git mv report_assets docs/figures`.
4. Move inside `docs/` as shown in 5.1 (`plans/`, `references/`).
5. Update every reference to a moved path:
   - constants in code: `RAW` and `OUT` in `scripts/make_report_assets.py`; `ASSETS` in `scripts/make_midterm_report.py` (also used by `make_final_report.py`); the output folder of `scripts/make_final_presentation_figures.py`; `A()` in `scripts/make_final_presentation.js`; the checks and text in `scripts/make_team_notebooks.py`;
   - docstrings, markdown links, and the "Where things are" table of `AGENTS.md`.
   Find them with a search for `Data Aug Project`, `report_assets`, `summaries/`, `docs/week`, `final_push_agent_brief`, `Project_3_Discussion_Summary`, `repo_cleanup_agent_prompt`, and the PDF and docx file names.
6. Regenerate the team notebooks with `python scripts/make_team_notebooks.py` (no `--check` needed; they carry no outputs). Do not touch `notebooks/demo/` or `notebooks/exp_A_real_only.ipynb`: their saved outputs are a record of real runs.
7. Add a ten-line `README.md`: this branch is the full project archive (decision, limitation and progress logs, summaries, figures, reports, slides, original scripts and notebooks); the release is on `main`.
8. Logs: add a progress entry dated with the day you work, listing the moves, and change the last sentence of D-029 to say the rename is done. Do not add D-026 to D-029, L-023 or L-024 again.
9. Checks: `python -m compileall src scripts` passes; a search for the old paths finds nothing outside `notebooks/demo/`, `notebooks/exp_A_real_only.ipynb` and log text that describes the past; every blob of the pre-cleanup tree is still present on `team-docs` under some path, apart from files you edited to update references (list them).
10. Commit on `team-docs` ("Organize repository: archive branch with full project history").

### Phase 2: packaging and environment, on `main`

`git switch main`, then `git merge --ff-only team-docs`. From here on, `main` moves ahead and `team-docs` stays behind.

1. **Packaging.** Add `pyproject.toml`: project name `xray-tip`, `requires-python = ">=3.11,<3.12"`, `src` layout, the package installed in editable mode by `uv sync`. After this, remove every `sys.path.insert` for `src`. Add `.python-version` with `3.11`.
2. **Dependencies.** Start from the working environment: run `pip freeze` in the conda env and pin the direct dependencies to those versions. Known versions on 2026-11-28: torch 2.11.0+cu128, torchvision 0.26.0+cu128, ultralytics 8.4.175, albumentations 2.0.8, opencv-python 5.0.0.93, numpy 2.4.6, pandas 3.0.6, scipy 1.17.1, matplotlib 3.11.2, pyyaml 6.0.3, tqdm 4.70.1, pillow 12.3.0, tabulate 0.10.0, ipykernel 7.4.0, jupyterlab 4.6.4, ipywidgets 8.1.9, nbconvert 7.17.1, nbclient 0.11.0. Direct dependencies of the release: torch, torchvision, ultralytics, albumentations, opencv-python, numpy, pandas, scipy, matplotlib, pyyaml, tqdm, pillow, tabulate, and the Jupyter packages. `python-docx` and `pptxgenjs` are needed only by the report and deck generators, which leave `main`; do not list them.
3. **PyTorch per platform.** Windows and Linux must get the CUDA 12.8 build (the RTX 5070 needs CUDA 12.8 or newer; an unpinned torch installs the CPU-only wheel on Windows). macOS must get the default PyPI build (MPS or CPU). In uv this is done with a named explicit index for `https://download.pytorch.org/whl/cu128` and `[tool.uv.sources]` entries for `torch` and `torchvision` with a platform marker. Read the current uv documentation on PyTorch before writing it; do not rely on memory for the syntax.
4. **Lock.** `uv` is not installed on this machine. Install it by the method the uv documentation gives for Windows. Run `uv lock`, then `uv sync` into `.venv`, then check `uv run python -c "import torch, xray_tip; print(torch.__version__, torch.cuda.is_available())"` prints a `+cu128` build and `True`. Confirm the lock file resolves for Windows, Linux and macOS (`uv lock --check`, and inspect the torch entries for all three platforms).
5. **Remaining library moves.** Paths, device selection, `background_pool`, `hsv_stats` and `hf_energy` are already in the library (section 3.3). Before `scripts/` goes, move in what the new notebooks share:
   - `raw_names`, `scan_number`, `load_manual` and the library build of `scripts/build_lab_library.py` into `xray_tip/lab.py` (needed by notebook 01 and the demo);
   - the set-rendering function `cmd_render` of `scripts/make_synthetic.py` into `xray_tip/synthesis.py` (the project's generation entry point);
   - `real_reference` of `scripts/check_synth_quality.py` into `xray_tip/quality.py` if more than one notebook uses it;
   - anything else used by more than one notebook, and everything that runs inside a `DataLoader` worker (Windows and macOS start workers with `spawn`, which cannot pickle functions defined in a notebook).
   Rule for the rest: used by one notebook only, it lives in that notebook. Keep the module docstrings and the D- and L- references in comments: they explain why the code is the way it is.
6. Update the message of `detector.check_cuda()` to name the `uv` environment instead of conda.
7. Delete `src/xray_tip/lab_masks.py` and `environment.yml`.
8. Commit ("Package the library, uv lock").

### Phase 3: the ten notebooks, on `main`

Write the notebooks listed in 7.3, then `git rm -r scripts notebooks/team notebooks/demo notebooks/exp_A_real_only.ipynb`. Details in section 7. Commit.

### Phase 4: Drive bundle (already built and uploaded)

1. Add `drive_bundle/`, `data/synth_samples/` and `outputs/` to `.gitignore`.
2. Check that `drive_bundle/SHA256SUMS.txt` still matches the two files (`sha256sum -c`). If it does not, stop and tell the user: the uploaded files would no longer match the README.
3. Extract `data/synth_samples/` from `drive_bundle/xray_tip_artifacts.zip` into the repository root, so the local tree has what a new user will have. Every other path in that archive already exists locally; do not overwrite it.

### Phase 5: README, `.gitignore`, removal of everything else

1. `git mv docs/report/final_report.pdf report/final_report.pdf`.
2. Write `README.md` (section 8) and copy the images to `assets/readme/`.
3. Replace `.gitignore` with a short one for this project: Python caches, `.venv/`, `.ipynb_checkpoints/`, `.DS_Store`, `.env`, `.claude/`, `pidray/`, `data/pidray_yolo/`, `data/synth/*/`, `data/synth_samples/`, `runs/`, `*.pt`, `video/`, `drive_bundle/`, `outputs/`. `uv.lock` must be tracked.
4. `git rm -r docs AGENTS.md CLAUDE.md`. This removes the files from disk too; that is fine, they are on `team-docs`.
5. Commit ("Minimal release: notebooks, README, lock file").

### Phase 6: verify, then report

Run every check in section 10. Fix what fails. Then add the closing log entries on `team-docs` (`git switch team-docs`, progress entry with what was done on `main` and the commit hashes, commit, `git switch main`). Finish with the report described in section 11.

## 7. Code and notebooks on `main`

### 7.1 Library `src/xray_tip/`

| Module | Contents | State |
|---|---|---|
| `paths.py` | `ROOT`, `to_repo_path`, `from_repo_path`, `pick_device`, `yolo_device` | exists |
| `pidray.py` | PIDray COCO JSON to the 3-class YOLO dataset and splits | exists |
| `synthesis.py` | Items, background pool, bag region, geometry, pairing file, calibration, blending, labels; plus set rendering | exists; add rendering |
| `rwsc.py` | RWSC-Fusion network, concat ablation, losses, triplet dataset, `Fuser`, checkpoints | exists |
| `detector.py` | Detector training, evaluation, logging, error galleries, run summary | exists |
| `quality.py` | Item-region statistics shared by the quality and analysis notebooks | exists |
| `lab.py` | Hand-drawn polygons to masks, cutouts, overlays, CSVs (from `build_lab_library.py`) | to create |

### 7.2 Where each script goes

| Script | New home |
|---|---|
| `build_lab_library.py` | `xray_tip/lab.py` + notebook 01 |
| `make_synthetic.py` (`pairings`) | notebook 03 |
| `fit_item_calibration.py` | notebook 03 |
| `train_rwsc.py` | notebook 04 |
| `check_rwsc_losses.py` | notebook 04 |
| `eval_rwsc_colour.py` | notebook 04 |
| `summarise_loss_tests.py` | notebook 04 |
| `check_run.py` (`generator`) | notebook 04 |
| `make_synthetic.py` (`render`) | `xray_tip/synthesis.py` + notebook 05 |
| `preview_synthetic.py` | notebook 05 |
| `check_run.py` (`rendered`) | notebook 05 |
| `analyze_synthesis.py` | notebook 06 |
| `check_synth_quality.py` | `xray_tip/quality.py` + notebook 06 |
| `analyze_fusion_metrics.py` | notebook 06 |
| `compare_sets_pixelwise.py` | notebook 06 |
| `run_detector.py` | notebook 07 |
| `check_run.py` (`detector`) | notebook 07 |
| content of `notebooks/exp_A_real_only.ipynb` | notebooks 02 and 07 |
| `compare_runs.py`, `compare_seeds.py` | notebook 08 |
| `knife_confusion.py`, `analyze_hidden_scissors.py`, `analyze_item_stats_by_split.py` | notebook 08 |
| `make_report_assets.py`, `make_midterm_report.py`, `make_final_report.py`, `make_final_presentation_figures.py`, `make_final_presentation.js`, `make_team_notebooks.py`, `make_demo_notebooks.py`, `make_exp_a_notebook.py`, `nbgen.py` | not ported; they stay on `team-docs` |

Nothing may be dropped silently. When you finish, every function of the 19 ported scripts is either in the library, in a notebook, or listed in your final report with the reason it was left out.

### 7.3 The notebooks

| # | File | Contents | Needs | Default run time |
|---|---|---|---|---|
| 00 | `00_setup_and_data_check.ipynb` | Environment and device check; checklist of every required file from the Drive bundle with a clear message and the README section name when one is missing; what each later notebook needs | nothing | seconds |
| 01 | `01_lab_item_library.ipynb` | Raw scans, hand-drawn polygons, masks, cutouts; rebuild of `data/lab/`; overview of the 44 items | git only | seconds |
| 02 | `02_pidray_dataset.ipynb` | PIDray to YOLO conversion, splits, leakage rule, label check on sample images | `pidray/` | about 20 s plus a first-time build |
| 03 | `03_synthesis_protocol.ipynb` | Bag region, size distribution, geometry, pairing file, item calibration fit | `pidray/`, notebook 02 | under 1 min with defaults |
| 04 | `04_rwsc_fusion.ipynb` | Network, losses, CPU loss checks, training loop, generator checks, colour check, loss-test table | bundle | under 2 min with defaults; training about 50 min per generator |
| 05 | `05_render_synthetic_sets.ipynb` | Rendering of each set from the pairing file, contact sheets, render checks | bundle | a 20-image demo render by default; a full set takes minutes |
| 06 | `06_synthesis_quality.ipynb` | Style comparison, FID/KID, background preservation, quality gates G1 to G5, Q^AB/F and edge intensity, analysis by class, overlap, scale and location | bundle; some steps need full sets | reads saved results by default |
| 07 | `07_detector_experiments.ipynb` | Shared detector settings, one experiment end to end, the list of all 26 runs with the exact call for each, run checks | bundle | reads saved runs by default; about 97 min per training run |
| 08 | `08_results_and_analysis.ipynb` | Three-seed comparison and reading rule, per-class tables, knife confusion, scissors on `test_hidden`, item statistics per split | bundle | under 2 min |
| 09 | `09_demo_pipeline.ipynb` | Interactive demo (7.4) | `pidray/`, generator weights | under 1 min |

**Rules for every notebook**

- Notebooks are the source of truth on `main`. Do not commit a notebook generator. You may build them with a throwaway script in your scratch directory.
- First cell: title, one paragraph on what the notebook does, a table of inputs and outputs, run time, and which Drive files it needs.
- Second cell: setup. Find the repository root by walking up to the folder that holds `pyproject.toml`, `chdir` there, import `xray_tip`. Print the root and the device (`xray_tip.paths.pick_device()`).
- Third cell: settings. Every former command-line argument becomes a named variable with a comment. Every slow or overwriting step has a flag that is `False` by default (`RUN_TRAINING`, `REBUILD`, `RENDER_FULL_SET`, ...). With the defaults a notebook only reads existing data and runs in the time stated above.
- A markdown cell before each function or step that says what it does and why, with the D- or L- number where one applies. Take this text from `scripts/make_team_notebooks.py`; it was written for exactly this purpose. D- and L- numbers refer to logs that live on `team-docs`; say so once per notebook.
- Never overwrite an existing run or set: new names by default, and the same refusal `train_rwsc.py` has today when a run directory exists.
- Anything a notebook writes goes to git-ignored locations (`runs/`, `data/synth/`, `data/pidray_yolo/`, `outputs/`). The exceptions are notebook 01 (rebuilds `data/lab/`, only with its flag on) and the calibration fit in notebook 03 (writes `configs/calibration.yaml`, only with its flag on).
- Kernel: the default `python3` kernel of the `uv` environment. Do not require a named kernel.
- Execute each notebook top to bottom with the defaults and save the outputs, so the notebooks show results on GitHub. Keep each notebook under 2 MB and the folder under 15 MB: show downscaled images.
- No absolute paths in sources or outputs. Print paths with `xray_tip.paths.to_repo_path`.
- Use `pick_device()` / `yolo_device()` everywhere; never write `device=0` or `"cuda"` in a notebook. Full training cells call `detector.check_cuda()` first.
- Notebooks 07 and 08 present the final comparison (A, B, B+, C3, D3 with seeds 0 to 2) as the main result and the optional conditions (C3-g1, E, F) and first-version generators (C v2, D v2) in clearly marked later sections.
- Analysis steps that read test images keep their "reporting only, never tune on this" notice (D-005).

### 7.4 The demo notebook `09_demo_pipeline.ipynb`

The user's requirement: a step-by-step walk through the pipeline in which they select an item, select a background, see the resizing and placement, select the augmentation technique and see the output.

Structure: one settings cell holds every choice as a plain variable; each step below is a section with a short explanation, one code cell and a figure; a final section offers the same choices as widgets.

| Step | What the user chooses | What is shown |
|---|---|---|
| 1. Check | nothing | Device; whether `pidray/` and the generator weights are present; a clear pointer to the README download section if not |
| 2. Item | `ITEM_ID` (for example `scan48_i1`) or a class and an index | Gallery of the 44 items by class; for the chosen item the raw scan, the hand-drawn polygon, the mask and the cutout |
| 3. Background | `BACKGROUND` as a file name, or `BACKGROUND_SEED` for a random one from the pool | The bag and the outline of the bag region; one sentence on which images are allowed as backgrounds (train split, none of our classes, D-005) |
| 4. Geometry and resizing | `ANGLE`, `FLIP`, and either `SCALE` or `TARGET_LONG_SIDE` in pixels (`None` draws a size from real PIDray boxes of that class) | The item before and after flip, rotation and resize; the feathered alpha; the real size distribution of the class with the chosen size marked; the zoom limits 0.4 to 1.5 and when they clip |
| 5. Placement | `POSITION` as `(x0, y0)` or `None` for a random valid position (at least 90% of the item on the bag region) | The item outline on the bag and the share of the item inside the bag region |
| 6. Calibration | follows the technique; can be forced on or off for the non-learned techniques | The item before and after the per-class, per-channel exponents |
| 7. Technique | `TECHNIQUE`, one of the list below, or `"all"` | The fused image, a zoom on the item, and the absolute difference to the original bag |
| 8. Label | nothing | The YOLO label line and the box drawn on the image |
| 9. Detector (optional flag) | `DETECTOR_RUN` | Predictions of a trained detector on the synthetic image |
| 10. Save (optional flag) | `SAVE` | Image and label written to `outputs/demo/` |

Techniques:

| Value | Method | Item | Weights |
|---|---|---|---|
| `alpha` | Plain paste (figures only) | raw | none |
| `multiplicative` | Multiplicative TIP, experiment B | raw | none |
| `multiplicative_cal` | Calibrated multiplicative, B+ | calibrated | none |
| `multiplicative_noise` | Noise-matched calibrated composite, F | calibrated | none |
| `rwsc_v3` | RWSC-Fusion with v3 losses, C3 | calibrated | `runs/rwsc/rwsc_v3/weights/last.pt` |
| `concat_v3` | Concatenation ablation, D3 | calibrated | `runs/rwsc/concat_v3/weights/last.pt` |
| `rwsc_v2` | First-version RWSC-Fusion, C v2 | raw | `runs/rwsc/rwsc/weights/last.pt` |
| `concat_v2` | First-version ablation, D v2 | raw | `runs/rwsc/concat/weights/last.pt` |

Requirements:

- Use the library functions the datasets were rendered with (`load_items`, `background_pool`, `bag_mask`, `transform_item`, `rotated_long_side`, `calibrate_item`, `place`, `blend`, `Fuser`, `yolo_line`). Build one pairing row from the user's choices and pass it to `place`, so the demo and the 3,000-image sets share one code path.
- A learned technique must get the items it was trained on. Each checkpoint stores its calibration (`Fuser.calibration`): use that, never a mismatched one.
- `"all"` shows every technique side by side on the same item, bag and position.
- It must run without an NVIDIA GPU. `Fuser` already picks CUDA, MPS or CPU; on this machine's CPU the v3 network takes 0.24 s per image.
- The widget section (`ipywidgets`: dropdowns for item, technique and background seed, sliders for angle and scale, a checkbox for flip, a Run button) calls the same function as the plain cells. The notebook must run completely and show saved outputs with the widget section untouched, because widgets do not render on GitHub and do not run under `nbconvert`.
- Validate inputs with helpful messages: unknown item id, an item too large for the bag, a position outside the image, missing weights.
- Save the outputs of one default example (one item, `TECHNIQUE = "all"`).

## 8. README

Order matters: **how to run comes first, the description second.** Use GitHub-flavoured Markdown, plain language, short sentences. Target reader: a grader or a student who has never seen the project.

**Part 1: run it**

1. Title, one sentence on what the project does, one figure (the method comparison).
2. **Quick start**: the shortest path to the demo, as a numbered list of at most six steps.
3. **Requirements**: Git, `uv`, about 15 GB of free disk for the download plus 8 GB for rebuilt data, Python is installed by `uv`. An NVIDIA GPU with CUDA 12.8 support is needed for training only; the demo and the result notebooks run on CPU or Apple Silicon.
4. **Setup**, with one subsection per operating system. Each has copy-paste commands in the right shell: install `uv`, clone, `uv sync`, check the install (`uv run python -c ...` printing the torch build and the device), start Jupyter (`uv run jupyter lab`). Take the `uv` install command for each system from the uv documentation.
   - **Windows 10/11** (PowerShell). Note the CUDA 12.8 build and the Windows long-path setting if extraction fails.
   - **macOS** (zsh). State that PyTorch uses MPS or CPU, that the team did not run the project on macOS, and that the demo and analysis are expected to work there (the CPU path was checked on Windows).
   - **Linux** (bash). CUDA 12.8 build, NVIDIA driver requirement. Add the WSL2 note: keep the repository and data on the Linux file system, not under `/mnt/c`.
   - A fallback for people who do not want `uv`: a virtual environment, the two torch install lines for CUDA and for macOS, then `pip install -e .`.
5. **Download the data and trained models.** This is the section the user asked for. It must contain:
   - the link: <https://drive.google.com/drive/folders/1e0Y8jLstm2m9PeiZoF5zKk0l12A0lyI8?usp=sharing> (Google Drive folder named **rwsc**);
   - "download both files": a table of `pidray.zip` (11.65 GB) and `xray_tip_artifacts.zip` (1.35 GB) with what each contains and its SHA-256 from section 5.3;
   - where to put them: move both zip files into the repository root (the folder that holds `README.md`) and extract them there; the extraction command per operating system (`tar -xf pidray.zip` and `tar -xf xray_tip_artifacts.zip` in PowerShell; `unzip` on macOS and Linux); how to check the checksum on each system;
   - a tree that shows where every folder must end up:

     ```
     <repo root>/
     ├── README.md
     ├── pidray/annotations/, train/, easy/, hard/, hidden/        from pidray.zip
     ├── runs/rwsc/..., runs/detect/..., runs/analysis/            from xray_tip_artifacts.zip
     ├── data/synth_samples/...                                    from xray_tip_artifacts.zip
     └── yolo26s.pt                                                from xray_tip_artifacts.zip
     ```

   - "run notebook 00 to confirm everything is in place";
   - the zip files can be deleted after extraction;
   - the official PIDray source as an alternative (`pidray.zip`, Google Drive file id `1UMq0CP20lKcraOTvsFMjiLjPfDam9jAp`, from the PIDray authors), and a statement that PIDray is the property of its authors and is for academic use under their terms.
6. **Run the demo**: open notebook 09, what to change, what you will see, with one screenshot or output figure.
7. **Run the full pipeline**: the notebook table of 7.3 with run times and which flags turn on the long steps; how to run a notebook without the browser (`uv run jupyter nbconvert --to notebook --execute ...`); the order to reproduce the final comparison from scratch and the total GPU time (26 detector runs at about 97 min, generators at about 50 and 40 min; take the measured times from the run directories).
8. **What is not in git**: a table of every git-ignored path, whether the Drive bundle provides it or a notebook rebuilds it.
9. **Troubleshooting**: `torch.cuda.is_available()` is `False`; a CPU-only torch was installed; kernel not found in VS Code (select `.venv`); out of memory (lower `batch`); hard links not supported on the drive (the code copies instead); a missing file reported by notebook 00.

**Part 2: what it is**

10. The problem and the idea (threat image projection, why X-ray is not copy-paste), from `docs/project_overview.md` sections 1 to 3.
11. The pipeline diagram and the data: 52 lab scans, 37 labelled, 44 items (19 knives, 8 wrenches, 17 scissors); PIDray splits (11,650 train, 2,946 validation, test easy 9,482, hard 3,733, hidden 5,005; 17,191 candidate backgrounds, 14,861 after removing those used as real training negatives); the leakage rule.
12. Methods: multiplicative TIP, item calibration, RWSC-Fusion as reimplemented (no official code exists), the concatenation ablation, and how the losses differ from the paper and why (D-018, D-020, D-024, L-013, L-016, L-017).
13. Experiments: the table of conditions A, B, B+, C3, D3, the optional ones, identical detector settings, three seeds.
14. Results: the three-seed mAP50-95 table for all classes and for knives on the three test sets, generated from `runs/analysis/seeds_summary.csv` (not typed by hand), the reading rule and its 10% chance rate (L-021), the supported and the inconclusive findings as stated in `docs/project_overview.md` section 6, `docs/summaries/08_interpretation.md` section 8.0 and the final report, and the synthesis-quality numbers (FID/KID, background MAE/PSNR/SSIM, Q^AB/F) from their files in `runs/analysis/`. Do not round or reword a finding into something stronger than the logs and the final report say (D-025). In particular: C3 ties B; the lead of C3 over B+ and D3 did not repeat with a second generator instance; calibration does not help; nothing is conclusive on `test_hidden`.
15. Limitations, short, from `docs/limitations.md` (few physical items, JPEG-only lab scans, scanner style gap, one GPU and one machine, generator-to-generator variation).
16. Repository layout: the tree of 5.2 with one line per entry.
17. Reproducibility: seeds, config files, hardware (one RTX 5070 12 GB, Windows 11), software versions from the lock file, what is deterministic and what is not.
18. The full report: link to `report/final_report.pdf`.
19. Project history: one paragraph pointing to the `team-docs` branch (logs, summaries, figures, slides, midterm report, original scripts).
20. References: RWSC-Fusion (Duan et al., CVPR 2023), Meta-TIP (Ma et al., IEEE TIP 2025), PIDray (IJCV 2023), Ultralytics. Link to the publishers' pages; do not put the PDFs on `main`.
21. Team and course (names only), and the license line (section 12).

Every command in the README must have been run by you on this machine, or be marked as not run. Every relative link and image in the README must resolve.

## 9. Things to avoid

- Do not delete git-ignored data, and do not "clean" `runs/` or `data/synth/` on disk. The user removes old runs themselves.
- Do not regenerate `pairings.csv` with `make_pairings`, and do not touch its contents: it is already portable.
- Do not rewrite `paths.py`, the device handling or the functions already moved (section 3.3). Use them.
- Do not start a training run to "test" a notebook. Test training cells with a tiny setting that writes to a new, clearly named scratch run (for example 20 iterations into `runs/rwsc/_smoke_cleanup`), then delete only that scratch run.
- Do not commit anything larger than 5 MB to `main`, any `.pt` file, or the Drive archives.
- Do not copy code blocks between notebooks. Shared code goes in the library.
- Do not add features, new experiments, or new analyses. This is a cleanup.
- Do not write a README sentence about a platform, command or result you did not verify.

## 10. Acceptance checks

Run all of them. Report each as pass or fail with the evidence. Checks 5, 7 and 8 passed on 2026-11-28 before your changes; they must still pass after them.

1. **Nothing lost.** Every blob of the tree at tag `pre-cleanup-2026-11-28` exists on `team-docs`, apart from files edited to update references (list those).
2. **Target tree.** `git ls-files` on `main` matches 5.2. No file over 5 MB. No `.DS_Store`, no `.pt`.
3. **No private data.** On `main`, `git grep -n -i -E "mepix|C:\\\\Users|C:/Users|anaconda3"` finds nothing, including inside notebook outputs. No e-mail address, student ID or key.
4. **Lock.** `uv lock --check` passes. `uv sync` in a fresh clone installs torch `+cu128` on this machine. The lock file has torch entries for Windows, Linux and macOS.
5. **Regression of rendering.** Render the first 50 pairings as `multiplicative` and as `multiplicative_cal` to scratch folders: images and labels must be byte-identical to `data/synth/multiplicative/` and `data/synth/multiplicative_cal/`. Render the first 50 with `runs/rwsc/rwsc_v3`: labels identical, images within 1 grey level of `data/synth/rwsc_v3/` at every pixel (they were byte-identical on 2026-11-28). Delete the scratch folders.
6. **Regression of the lab library.** Rebuilding `data/lab/` with the new `lab.py` leaves `git status` clean for the PNG and CSV files.
7. **Regression of the PIDray conversion.** Building the YOLO dataset into a scratch folder gives the counts of the existing `data/pidray_yolo/split_info.json` and identical label files for all five splits. Delete the scratch folder.
8. **Regression of the results.** The comparison tables produced by notebook 08 equal `runs/analysis/seeds_summary.csv` and `seeds_pairs.csv` as they are today. The quality table of notebook 06 equals `runs/analysis/synth_quality_v3.csv`.
9. **Notebooks.** All ten run top to bottom with default settings through `uv run jupyter nbconvert --execute`, with no error output, in the stated time.
10. **Fresh-user test.** Clone `main` into a new folder outside the repository. `uv sync`. Extract `drive_bundle/xray_tip_artifacts.zip` there; provide `pidray/` by extracting `drive_bundle/pidray.zip` (or by a directory junction to the existing folder if disk space is short, and say which you did). Run notebooks 00, 02 and 09. All pass without touching the original folder.
11. **No GPU.** Run notebook 09 once with the device forced to CPU. It completes.
12. **Linux.** If WSL2 with a Linux distribution is available on this machine, repeat check 10 there with the repository on the Linux file system. If it is not available, do not install it; the README states that the Linux and macOS instructions were not executed.
13. **README.** Every relative link and image resolves. The results table equals the CSV. Each command block was run or is marked. The Drive link, the folder name, the two file names, sizes and checksums equal section 5.3.
14. **Bundle.** The two archives in `drive_bundle/` still match `SHA256SUMS.txt`.

## 11. Final report to the user

Keep it short and factual:

- The two branch tips (hash and one-line description) and the safety tag.
- `git ls-files` summary of `main` (file counts per folder, total size).
- The acceptance checks as a table: check, pass or fail, evidence.
- Confirmation that the Drive archives were left unchanged and still match their checksums.
- Every placeholder still in the README (section 12).
- Anything left out, anything not verified, and anything you had to decide that this brief did not cover.
- The existence of the `final-deliverables` worktree and branch.
- A reminder that nothing was pushed, and the commands to push `main` and `team-docs` when the user is ready.

## 12. Items that need the user

Do not block on these. Use the placeholder, continue, and list them in the final report.

| Item | What to do | Note |
|---|---|---|
| Google Drive link | settled: use the link and folder name of section 5.3 | The user must keep the folder shared as "anyone with the link can view" |
| Final report | settled: `report/final_report.pdf` | It was written for the team to review (D-025); if the team edits it later, the user replaces the file |
| License | no `LICENSE` file; README says "License: to be decided by the team" | Note in the final report that Ultralytics is AGPL-3.0 and PIDray has its own academic terms |
| Team member names | read the three names from `AUTHORS` in `scripts/make_midterm_report.py` (on `team-docs`) | Ask the user to confirm spelling; no student IDs |
| Course name | "COSC 635 (Deep Learning System Design), Fall 2026, Project 3" as in `docs/project_overview.md` | The course brief file is titled ECCE 735; ask the user which to print |
| Re-hosting PIDray | settled by the user (D-027) | The README also gives the official source and the academic-use statement |
| Old data on disk | nothing deleted | Tell the user which git-ignored folders are no longer needed (`video/` 18 GB, old synthetic sets, loss-test runs, `drive_bundle/` once the upload is confirmed) so they can remove them themselves |

## 13. If time runs short

The deadline is 2026-12-01. Do the phases in order and never skip the checks of a phase you finished. If you cannot finish everything, this is the order of importance:

1. Phases 0 and 1 (nothing lost, `team-docs` exists).
2. Phase 2 (`pyproject.toml`, lock file): without it nobody else can install anything.
3. Notebook 09 (demo), notebook 00, and the README with the Drive instructions.
4. Notebooks 01 to 08. If one cannot be finished, keep its source script in a `scripts/` folder on `main` for that part only, say so in the README, and list it in the final report. A working script is better than a broken notebook.
