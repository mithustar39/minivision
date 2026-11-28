# Development log

Entries are written after each session with: goal, implementation, decisions, problems, results, and next steps. Unfinished work is labeled as such.

## 2026-11-27 — Environment inspection and repository initialization (part 1)

### Goal

Inspect the development environment, create the repository, and establish initial documentation before touching the dataset or model.

### Environment

- This laptop: ASUS VivoBook X515EA; ~391 GB free on `C:`.
- This laptop uses an Intel i7-1165G7 (4 cores / 8 threads) with 16 GB RAM and Intel Iris Xe integrated graphics.
- No NVIDIA GPU or `nvidia-smi` on this machine.
- Another laptop has an RTX GPU and will be used for training.
- Python 3.12.4; Git 2.55; GitHub CLI 2.102 logged in as `mithustar39`; `g++` 16.1.0 (MSYS2).
- Existing Python packages: NumPy, Pillow, pandas. Missing: OpenCV, PyTorch, ONNX, ONNX Runtime, Matplotlib, scikit-learn.
- No existing `minivision` repository on GitHub.

### Implemented

- Initialized the local Git repository on `main` and created the public GitHub repository `mithustar39/minivision` with `origin` pointing to it.
- Added `.gitignore` for virtual environments, caches, downloaded data, model artifacts, and logs.
- Added `requirements.txt` with the first three dependencies only: NumPy, OpenCV, Matplotlib.
- Added `README.md` and the initial docs: `design.md`, `devlog.md`, `experiments.md`, `results.md`.
- Created a `.venv` in the project folder and installed the stage-1 dependencies: NumPy 2.5.5, OpenCV 4.14.0.94, Matplotlib 3.11.2 (verified by import).

### Results

Repository skeleton and baseline documentation created. No dataset inspection, training, or benchmark has been performed yet.

### Next steps

1. Confirm the virtual environment and install dependencies.
2. Inspect DeepPCB: download source, file layout, image pairs, and annotation format.
3. Write down exact labels and a leakage-safe train/test plan before any model code.

## 2026-11-27 — Hardware constraints and DeepPCB inspection (part 2)

### Goal

Record the updated constraints and inspect the actual DeepPCB files before choosing a model or writing training code.

### Implemented

- Cloned the upstream DeepPCB repository into ignored `data/deeppcb/upstream` with `git clone --depth 1` (repository size about 86 MB).
- Inspected the split files, image pairs, and annotations with a temporary script kept in the ignored `data/` directory.
- Generated `assets/images/deeppcb_sample_annotated.png` as evidence of the annotation format (tested image with boxes, next to its template).

### Findings

- Official split: 1,000 training IDs and 500 test IDs; no individual ID appears in both.
- Train and test share several `groupNNNNN` prefixes, so images from the same board group can appear on both sides. A group-disjoint split would be more conservative; this is an open decision.
- Each sample has a `*_test.jpg` (defective) and `*_temp.jpg` (defect-free template), both 640×640×3.
- The split files list stale image paths without the `_test.jpg` suffix; all 1,500 need suffix repair before use.
- Upstream README says annotations are comma-separated, but the actual files are whitespace-separated: `x1 y1 x2 y2 type`. Six classes: 1 open, 2 short, 3 mousebite, 4 spur, 5 copper, 6 pin-hole.
- Boxes per image range from 1 to 15. Annotation counts: open 1,942; short 1,506; mousebite 1,965; spur 1,625; copper 1,474; pin-hole 1,501.
- Upstream states the dataset is for research use only.

### Decisions

- No model or training code written yet; the format had to be confirmed first.
- Keep the raw dataset out of Git; commit only small derived evidence images such as the sample visualization.

### Problems

- Stale split paths and a documentation/format mismatch would have broken a naive training pipeline. Both were found by inspecting real files, not by trusting the README.
- Group overlap between splits needs an explicit choice before evaluation.

### Next steps

1. Decide the split policy (official vs. group-disjoint).
2. Build the OpenCV differencing baseline using the aligned test/template pairs.
3. Only after that, choose a model approach.

## 2026-11-27 — Classical OpenCV baseline (part 3)

### Goal

Build the first real detection code: use the aligned template to find suspect regions without any machine learning.

### Implemented

- Added `src/cv_baseline.py`. It accepts `--test`, `--template`, optional `--annotation`, and `--output`, plus `--threshold` and `--min-area`.
- The pipeline is: grayscale difference → threshold → morphological opening → dilation → contours → bounding boxes above a minimum area.
- Green boxes are ground truth (when an annotation file is supplied); red boxes are baseline predictions.
- Saved `assets/images/baseline_vs_ground_truth.png` as evidence.

### How parameters were chosen

A probe on sample `20085000` showed 8,272 non-zero difference pixels and a maximum difference of 255. Thresholds of 50, 100, and 150 produced identical contours, so 50 was chosen. A 3×3 opening removes specks; a 3×3 dilation joins nearby pieces. These are starting values, not tuned results.

### Results (qualitative, not a benchmark)

| Image | Ground-truth boxes | Baseline candidates |
| --- | --- | --- |
| 20085000 | 6 | 7 |
| 20085001 | 7 | 3 |
| 20085002 | 7 | 5 |

Some candidates merge two nearby defects or land on alignment noise; several real defects are missed. This confirms the baseline has value as a reference but is not reliable detection.

### Decisions

- Keep parameters as command-line arguments so experiments do not require editing code.
- Do not compute precision/recall yet; the goal at this stage is visual understanding.

### Problems

- Dilation merges adjacent defects into one large box; skipping dilation produces many small fragments.
- Low candidate counts on samples 20085001 and 20085002 show that a single global threshold does not handle all images well.

### Next steps

1. Review the comparison image visually.
2. Decide the split policy before any training.
3. Choose a model approach.

## 2026-11-27 — Baseline evaluation on the full test split (part 4)

### Goal

Turn the three spot checks into a real measured result on all 500 official test images.

### Implemented

- Added `src/evaluate_baseline.py`. It repairs the stale split paths, runs `find_defects` on each pair, and matches predictions to ground truth using IoU ≥ 0.33.
- Added `--split`, `--limit`, and `--dilate` arguments so development and final evaluation use the same code.
- Added a `--dilate` argument to `cv_baseline.py` as well.
- Saved the final measurement in `benchmarks/baseline_metrics.json`.

### Problem found and corrected

I first compared dilation values on the test split. That is test-set tuning: choosing a parameter using the final exam makes the score optimistic. I deleted those exploratory files and repeated the choice on the first 100 images of `trainval.txt` instead.

Training-subset sweep (100 images):

| Dilation | F1 |
| --- | --- |
| 3 | 0.028 |
| 5 | 0.096 |
| 7 | 0.201 |
| 9 | 0.365 |
| 11 | 0.559 |
| 13 | 0.633 |

Dilation 13 was chosen from this training subset and then evaluated once on the test split.

### Final baseline result

| Metric | Value |
| --- | --- |
| Ground-truth boxes | 3,140 |
| Predicted boxes | 6,863 |
| True positives | 2,888 |
| False positives | 3,975 |
| False negatives | 252 |
| Precision | 0.4208 |
| Recall | 0.9197 |
| F1 | 0.5774 |

### Interpretation

The baseline finds about 92% of real defects but draws far too many boxes, so precision is only 42%. It is a useful reference, not a usable inspector. Any model we train should clearly beat this F1 and, importantly, reduce false positives.

### Decisions

- Keep only the final metrics JSON in Git; exploratory sweep files were deleted.
- Evaluate boxes without class labels because the baseline does not classify defects.

### Next steps

1. Decide the split policy (official vs. group-disjoint) before model training.
2. Choose a small model approach.
3. Add PyTorch/ONNX dependencies only when that component starts.

## 2026-11-27 — Validation plan chosen

### Goal

Close the split decision before model preparation begins.

### Decision

Use **4-fold group cross-validation** as the primary validation plan. Whole board groups are held out; the official 1,000/500 split is no longer the main result.

### Data used for the decision

Group sizes from all 1,500 images:

| Group | Images |
| --- | --- |
| group20085 | 325 |
| group00041 | 221 |
| group13000 | 216 |
| group12100 | 146 |
| group92000 | 120 |
| group77000 | 107 |
| group44000 | 100 |
| group12300 | 98 |
| group50600 | 79 |
| group90100 | 74 |
| group12000 | 14 |

Proposed folds, balanced by image count while keeping groups whole:

| Fold | Groups | Test images |
| --- | --- | --- |
| 1 | group20085, group90100 | 399 |
| 2 | group00041, group77000 | 328 |
| 3 | group13000, group44000, group50600 | 395 |
| 4 | group12100, group92000, group12000, group12300 | 378 |

### Consequences

- Four training runs and four evaluations are required.
- The result estimates generalization to unseen board designs and shows variance across folds.
- This costs substantially more compute than a single official-split run.

### Next steps

1. Implement the fold splitter and annotation converter.
2. Add PyTorch dependencies.
3. Train the first fold and measure actual runtime before scheduling the remaining three.

## 2026-11-27 — Fold and label preparation (part 5)

### Goal

Convert DeepPCB annotations and folds into a format the trainer can read.

### Implemented

- Added `src/prepare_data.py`. It loads all 1,500 pairs, repairs the stale image paths, groups them by `groupNNNNN`, and writes four YOLO dataset YAML files under ignored `data/yolo`.
- Added `src/visualize_labels.py` and saved `assets/images/yolo_label_check.png`.
- Copied 1,500 images into `data/yolo/images` and wrote 1,500 matching label files into `data/yolo/labels`.

### Conversion

DeepPCB `x1 y1 x2 y2 type` became YOLO `class x_center y_center width height`, normalised by 640. Type 1–6 became class 0–5.

Example: `409 394 435 422 3` → `2 0.659375 0.637500 0.040625 0.043750`.

### Fold counts

| Fold | Train | Validation |
| --- | --- | --- |
| 1 | 1,101 | 399 |
| 2 | 1,172 | 328 |
| 3 | 1,105 | 395 |
| 4 | 1,122 | 378 |

The image and label directories each contain exactly 1,500 files.

### Problems

- Stale split paths were repaired as in earlier stages.

### Next steps

1. Add PyTorch/Ultralytics dependencies.
2. Train fold 1 on the RTX laptop and measure runtime.
3. Review failure cases before training the remaining folds.
