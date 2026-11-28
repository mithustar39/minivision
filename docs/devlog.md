# Development log

Entries are written after each session with: goal, implementation, decisions, problems, results, and next steps. Unfinished work is labeled as such.

## 2026-11-27 — Environment inspection and repository initialization (part 1)

### Goal

Inspect the development environment, create the repository, and establish initial documentation before touching the dataset or model.

### Environment

- Laptop: ASUS VivoBook X515EA; Intel i7-1165G7 (4 cores / 8 threads); 16 GB RAM; Intel Iris Xe integrated graphics; ~391 GB free on `C:`.
- No NVIDIA GPU or `nvidia-smi` on this machine.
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
