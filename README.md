# MiniVision

Offline PCB (printed circuit board) visual defect inspection prototype.

MiniVision uses computer vision and machine learning to find and localize visible defects in PCB images. It is an engineering prototype whose main purpose is to explore software engineering, computer vision, embedded deployment, and performance optimization together.

## Goals

- Build an end-to-end pipeline: image input → preprocessing → defect detection → results.
- Deploy inference locally on a Raspberry Pi 4 (4 GB RAM).
- Measure latency, memory use, and accuracy across CPU, GPU, and Raspberry Pi.
- Document decisions, debugging, and evidence so the work can be explained clearly.

## Architecture (provisional)

```mermaid
flowchart TD
    A["PCB Image Input"] --> B["Image Preprocessing"]
    B --> C["Defect Detection Model"]
    C --> D["Post-processing"]
    D --> E["Defect Classification and Localization"]
    E --> F["Inspection Results"]

    G["DeepPCB Dataset"] --> H["Data Preparation"]
    H --> I["Model Training on GPU Laptop"]
    I --> J["Model Evaluation"]
    J --> K["ONNX Export"]
    K --> C

    L["PC CPU"] --> M["Performance Benchmarking"]
    N["PC GPU"] --> M
    O["Raspberry Pi CPU"] --> M
    C --> M
    M --> P["Latency, Memory and Accuracy Comparison"]
```

This diagram is a plan, not a description of finished code. It will change where real results or feasibility require it.

## Technology stack

Python, OpenCV, NumPy, Matplotlib, PyTorch, ONNX, ONNX Runtime, Git/GitHub, Linux/Raspberry Pi OS. Dependencies are added to `requirements.txt` only when the corresponding component is implemented.

## Current status (2026-11-27)

| Component | Status |
| --- | --- |
| Development environment inspection | Done |
| GitHub repository and initial documentation | Done |
| DeepPCB download and annotation inspection | Done — format and splits verified |
| Classical CV baseline | Done — measured on 500 test images |
| 4-fold group data preparation | Done — labels converted and folds written |
| Model training and evaluation | Not started |
| ONNX export and Raspberry Pi deployment | Not started |
| Performance benchmarking | Not started |

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

On Linux/Raspberry Pi, activation is `source .venv/bin/activate`. The dataset and model files are deliberately not committed. Clone DeepPCB into `data/deeppcb/upstream`, then run `python src/prepare_data.py` to generate the 4 folds and YOLO labels under `data/yolo`.

Training dependencies are listed separately in `requirements-train.txt` so the Raspberry Pi does not need to install PyTorch. Install them only on the machine with the NVIDIA GPU.

## Documentation

- [Design](docs/design.md) — problem, requirements, architecture, decisions.
- [Development log](docs/devlog.md) — what was done, problems encountered, next steps.
- [Experiments](docs/experiments.md) — setup, hypotheses, benchmark methodology.
- [Results](docs/results.md) — measured outcomes and limitations.

## Development workflow


## Evidence

- [Annotated DeepPCB sample](assets/images/deeppcb_sample_annotated.png) — tested image with ground-truth boxes beside its defect-free template.
- [Baseline vs. ground truth](assets/images/baseline_vs_ground_truth.png) — red boxes from image differencing, green boxes from the dataset annotation.
- [Baseline metrics](benchmarks/baseline_metrics.json) — precision, recall and F1 on the 500-image test split.
- [YOLO label check](assets/images/yolo_label_check.png) — converted annotations drawn on a DeepPCB image.

Baseline numbers are measured and recorded above. Model accuracy and runtime numbers are not claimed yet; they will be recorded in `docs/results.md` only after they are taken.
