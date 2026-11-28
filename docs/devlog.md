# Development log

Entries are written after each session with: goal, implementation, decisions, problems, results, and next steps. Unfinished work is labeled as such.

## 2026-11-27 — Environment inspection and repository initialization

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
