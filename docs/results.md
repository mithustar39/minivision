# Results

**Status:** the classical CV baseline has been measured. Model and inference results are still unmeasured and remain marked as such.

## Classical CV baseline

| Metric | Value | Conditions |
| --- | --- | --- |
| Ground-truth boxes | 3,140 | Official `test.txt` split, 500 images |
| Predicted boxes | 6,863 | Threshold 50, min area 50, dilation 13 |
| True positives | 2,888 | IoU ≥ 0.33, box-level only |
| False positives | 3,975 | Box-level only |
| False negatives | 252 | Box-level only |
| Precision | 0.4208 | 2,888 / 6,863 |
| Recall | 0.9197 | 2,888 / 3,140 |
| F1 | 0.5774 | Harmonic mean of precision and recall |

Evidence: [baseline_metrics.json](../benchmarks/baseline_metrics.json).

Notes:
- Dilation 13 was selected on a 100-image subset of the **training** split, then evaluated once on the test split.
- The baseline does not predict defect classes, so boxes are matched without class labels.
- High recall with low precision means it finds most real defects but produces many false alarms.

## Model evaluation

| Metric | Value | Test set / conditions | Evidence |
| --- | --- | --- | --- |
| Precision | Not measured | TBD | TBD |
| Recall | Not measured | TBD | TBD |
| mAP or patch accuracy | Not measured | TBD | TBD |

## Inference performance

| Platform | Precision | Avg latency | p95 latency | Throughput | Peak memory | Runs | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Dev laptop CPU | TBD | Not measured | Not measured | Not measured | Not measured | TBD | TBD |
| RTX laptop CPU | TBD | Not measured | Not measured | Not measured | Not measured | TBD | TBD |
| RTX laptop GPU | TBD | Not measured | Not measured | Not measured | Not measured | TBD | TBD |
| Raspberry Pi 4 CPU | TBD | Not measured | Not measured | Not measured | Not measured | TBD | TBD |

## Limitations and lessons learned

To be written after implementation and measurement. No claims are made in advance.
