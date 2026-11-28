# Design

Status: initial design. Details marked "TBD" must be confirmed from the actual dataset and implementation before they are treated as decisions.

## Problem definition

Given a PCB image, identify and localize visible defects (for example: missing holes, mouse bites, open circuits, short circuits, spurs, spurious copper). The system must run offline, including inference on a Raspberry Pi 4, and must be measurable and explainable.

This is a prototype for learning and demonstration. It is not an industrial inspection system: no production claims, no guaranteed recall, no integration with manufacturing equipment.

## Requirements

### Functional

1. Load a PCB image and produce a visual result showing detected defect locations.
2. Establish an OpenCV-based comparison/differencing baseline before using ML.
3. Train a small detection or patch-classification model from DeepPCB annotations.
4. Export the model to ONNX and run inference on the Raspberry Pi 4.
5. Measure latency, memory use, and accuracy on the available hardware.

### Non-functional

- Fully offline after initial setup; no paid APIs or cloud inference.
- Raspberry Pi 4 (4 GB) is the deployment target, not a training machine.
- Code should be readable and testable, with no hidden fallback behavior.

## System architecture

The provisional pipeline and data/benchmark paths are recorded in the [README architecture diagram](../README.md#architecture-provisional). In sequence:

1. **Input/preprocessing:** load image, resize/normalize as required by the model (exact steps TBD).
2. **Detection:** produce candidate defects with bounding boxes or patch-level labels.
3. **Postprocessing:** convert model output to displayable boxes/labels; suppress duplicates if applicable.
4. **Results:** overlay and save/display inspection output.
5. **Training path:** dataset → annotation conversion → training on another laptop with an RTX GPU → evaluation → ONNX export.
6. **Benchmark harness:** same images and preprocessing across devices; separate timing of preprocessing, inference, and postprocessing.

## Trade-offs and decisions

Design choices with their practical consequences for the system.

| Decision | Gained | Cost accepted | Status |
| --- | --- | --- | --- |
| Classical CV baseline before ML | Reference point with no training required | Fixed rules cannot classify defect types and produce many false positives | Done — measured on 500 test images |
| Use DeepPCB as the initial dataset | Aligned pairs and visible-defect boxes already available | Research-only licence; stale split paths; group overlap between splits | Inspected |
| Keep datasets and weights out of Git | Clean repository history | Data and weights must be downloaded/generated separately | Applied in `.gitignore` |
| Use dilation 13 for the baseline | Recall 0.9197 — few real defects missed | Precision 0.4208 from false alarms; nearby defects can merge into one box | Applied |
| PyTorch → ONNX for deployment | Train locally; run the same model on x86 and ARM through ONNX Runtime | Extra export and prediction-consistency step | Planned |
| No cloud dependencies | Fully offline and no paid APIs | No external acceleration available | Applied as a constraint |
| Prefer patch classification if detection training stalls | Simpler training pipeline and export | Box location limited to patch grid; more patches to process per image | Contingency |
| 4-fold group cross-validation as primary validation | Honest generalization estimate across board designs; measures variance | Four training runs and four evaluations | Chosen |

### Questions resolved while reading the data and code

- **Which image has defects?** `*_test.jpg` is the defective board; `*_temp.jpg` is the clean template. Confirmed by inspecting the files.
- **Do the split files point to real images?** No. All 1,500 paths lack the `_test.jpg` suffix. The loader repairs this before reading.
- **Are annotations comma-separated?** No. The upstream README says they are, but real files use spaces: `x1 y1 x2 y2 type`. After correcting the parser, 0 boxes were malformed.
- **Are labels circles?** No. They are axis-aligned rectangles with a class ID.
- **Is "test image" the same as "test split"?** No. Every test-split image has defects. The split is practice data versus held-out evaluation data.
- **Does a dilation value mean a number of images?** No. It is the size of the square kernel in pixels. Larger values inflate blobs more.
- **Can parameters be chosen using the test split?** No. Dilation was chosen on a 100-image training subset, then evaluated once on the test split.

## Constraints and open questions

- DeepPCB has been inspected: 640×640 test/template pairs, whitespace-separated `x1 y1 x2 y2 type` boxes, 1,000/500 official split. Two caveats: split image paths need a `_test.jpg` suffix, and some `groupNNNNN` prefixes occur in both splits. Validation will use 4-fold group cross-validation with whole groups held out, not the official split.
- Training requires another laptop with an RTX GPU; this laptop has only integrated Intel Iris Xe graphics.
- Raspberry Pi OS version, ONNX Runtime availability, and storage must be checked on the Pi itself.
- Camera/webcam input is optional and only after file-based inference works.


