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

## Design decisions so far

| Decision | Reason | Status |
| --- | --- | --- |
| Classical CV baseline before ML | Gives a reference point and teaches what simple differencing can/cannot do | Implemented — qualitative check |
| Use DeepPCB as the initial dataset | Public dataset with visible-defect annotations and aligned image pairs | Not yet inspected |
| PyTorch → ONNX for deployment | Trains locally; ONNX Runtime supports x86 and ARM | Planned |
| Keep datasets and weights out of Git | Large binary files would bloat repository history; download/generate them instead | Applied in `.gitignore` |
| No cloud dependencies | Offline requirement and cost control | Applied as a constraint |

## Constraints and open questions

- DeepPCB has been inspected: 640×640 test/template pairs, whitespace-separated `x1 y1 x2 y2 type` boxes, 1,000/500 official split. Two caveats: split image paths need a `_test.jpg` suffix, and some `groupNNNNN` prefixes occur in both splits. The split policy (official vs. group-disjoint) is still an open decision.
- Training requires another laptop with an RTX GPU; this laptop has only integrated Intel Iris Xe graphics.
- Raspberry Pi OS version, ONNX Runtime availability, and storage must be checked on the Pi itself.
- Camera/webcam input is optional and only after file-based inference works.


