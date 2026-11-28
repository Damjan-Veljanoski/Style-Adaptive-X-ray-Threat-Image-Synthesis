# Week 1 plan: Sunday 2026-10-11 to Saturday 2026-10-17

**Goal for the week:** by Saturday the data is ready, the pipeline works end to end on a few images, and Experiment A (real-only detector) is running.

Context: midterm report and presentation due 2026-10-28; all work done by 2026-10-26, Oct 27 for the report, slides and rehearsal (D-014). Overall milestones are in `progress.md`; next weeks in `week2.md` and `week3.md`; project summary in `project_overview.md`.

## Done by Saturday, Oct 17

| # | Deliverable | Owner | Done when | Status |
|---|---|---|---|---|
| 1 | Environment works on the RTX 5070 | Member 3 | PyTorch (CUDA 12.8+) and Ultralytics are installed, a 1-epoch YOLO test run finishes on the GPU, and the team has decided between WSL2 and Windows. | done except the OS decision: conda env `xray-tip` (torch 2.11.0+cu128) runs on the 5070 under Windows; 1-epoch test run passed |
| 2 | PIDray downloaded and inspected | Member 1 | `pidray.zip` is unpacked on an SSD, the annotation format is known, and knife/wrench/scissors instances are counted per split. | done (original release, `pidray/`) |
| 3 | Email to course staff about the expanded PIDray release (L-009) | anyone | Sent. | done |
| 4 | Scan manifest | Member 1 | `manifest.csv` covers all 52 scans: class, item, number of objects, usable or not. | done: `data/lab/manifest.csv` (generated) |
| 5 | Masks and cutouts | Member 1 (others help) | Every usable object has a mask with no zipper pulls and no pliers (D-007), plus a white-background PNG cutout (D-008). | in progress: automatic masks too rough (L-010); hand-drawn polygons in `data/lab/manual/` (D-012), 1 of 46 scans done (scan 6) |
| 6 | PIDray in 3-class YOLO format | Member 3 | Train, val and easy/hard/hidden test sets exist (D-005), plus a list of training images with none of our three classes to use as backgrounds. | done: `data/pidray_yolo/` (built by the Experiment A notebook) |
| 7 | Detector settings fixed; Experiment A started | Member 3 | Model, image size, epochs, seed and JPEG augmentation are logged as a D-entry, and training is running. | done: settings fixed (D-013); Experiment A trained and evaluated (`runs/detect/expA_real_only`) |
| 8 | Simple compositor v0 | Member 2 | Pastes a cutout into a PIDray bag (alpha blending and multiplicative TIP), writes the YOLO label, and boxes have been drawn on 20 outputs to check they are correct. | not started |
| 9 | Repo set up and committed | anyone | Folder layout, `.gitignore` (no datasets or weights), environment file, and docs committed. | in progress: layout, `.gitignore`, `environment.yml` done; not committed yet |

## Day by day

### Sun–Mon (Oct 11–12): start the slow tasks first
- Start the 11 GB PIDray download. It runs in the background.
  ```bash
  pip install gdown
  gdown 1UMq0CP20lKcraOTvsFMjiLjPfDam9jAp -O pidray.zip
  ```
  If Google blocks it ("too many users have downloaded this file"), open the [file page](https://drive.google.com/file/d/1UMq0CP20lKcraOTvsFMjiLjPfDam9jAp/view) while logged in, use "Make a copy", and download your copy. Needs at least 25 GB free on an SSD.
- Email the course staff about the expanded PIDray release (contact named in the brief: divya.velayudhan@ku.ac.ae).
- Set up the environment and the repo, and commit the docs.
- Member 1 starts the manifest, then the masks. Masks are the slowest manual task, so split the scans between all three members if possible (about 16 each).

### Tue–Wed (Oct 13–14): build on the data
- Member 3: inspect PIDray and write the conversion to 3-class YOLO format.
- Member 2: build the compositor using the first finished masks and a handful of PIDray bags. It does not need the full dataset yet.

### Thu (Oct 15): start Experiment A
- Fix the detector settings and log them in `decisions.md`.
- Run a short test on a small subset, then launch the full Experiment A overnight.

### Fri–Sat (Oct 16–17): finish and check
- Finish all masks and cutouts.
- Run the compositor on many images and check the boxes visually.
- 30-minute team sync; update `progress.md`, `decisions.md` and `limitations.md`.

## Not this week
- **RWSC-Fusion implementation.** Member 2 can read the paper and sketch the network in spare time; implementation starts in week 2.
- **Experiment B, synthesis metrics, report writing.** Week 2.

## Risks
| Risk | Response |
|---|---|
| The PIDray download fails or is slow | Start it on day 1. If Google blocks it, use "Make a copy" in your own Drive. |
| Masks take longer than expected | Split the scans across all three members. |
| Experiment A starts after Thursday | It is the one result the midterm needs, so protect this date over everything else. |
