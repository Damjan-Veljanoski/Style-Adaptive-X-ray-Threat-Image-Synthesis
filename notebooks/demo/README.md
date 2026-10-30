# Demo notebooks

Short notebooks for showing the project live: each one runs **one example** of a pipeline stage in well under a minute on the RTX 5070. They import the real code from `src/` and `scripts/` and use the existing data, trained weights and runs. They write nothing to the repository. The saved outputs show what each notebook produces, even before it is run.

Kernel: **Python (xray-tip)**. Run all cells. To show a different example, change the parameter cell at the top (sample id, seed, image).

| Notebook | Shows | Parameter |
|---|---|---|
| `00_pipeline_in_one_example` | the whole pipeline: lab item + bag → B and C composites → automatic label → detectors A and B on a real test image | `SAMPLE_ID`, `TEST_IMAGE` |
| `01_lab_items` | one scan: hand-drawn polygons → masks → cutouts; all 44 items | `MANUAL` |
| `02_pidray_dataset` | split sizes; training and test images with ground truth | `SEED` |
| `03_synthesis` | one pairing step by step (bag region, transform, blend, label); fresh random pairings | `SAMPLE_ID`, `SEED` |
| `04_rwsc_fusion` | the same sample with alpha paste, B, C (RWSC-Fusion) and D (concat); how much each network changes the bag | `SAMPLE_ID` |
| `05_detectors` | detectors A–D on one real test image (by default one where B finds a knife that A misses) | `SPLIT`, `IMAGE`, `SEED` |
| `06_results` | metric tables and charts read from the saved runs; FID/KID; background preservation | — |

Regenerate the notebooks (and their saved outputs) with:

```bash
python scripts/make_demo_notebooks.py --execute
```

The full explanation of every function is in `../team/`.
