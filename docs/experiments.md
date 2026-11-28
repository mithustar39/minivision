# Experiments

Status: plan only. No measurements have been taken; every value must be filled in from real runs.

## Hypotheses to test

1. **Classical CV baseline:** simple aligned-image differencing will find some visible defects but will fail on registration noise and subtle defects.
2. **Model inference:** a small model exported to ONNX will produce predictions consistent with the PyTorch model within an agreed tolerance.
3. **Hardware:** inference latency differs meaningfully between PC CPU, RTX GPU, and Raspberry Pi 4 CPU.
4. **Quantization:** INT8 may be faster and smaller than FP32 on ARM, but this must be measured; accuracy cost must be quantified.

## Benchmark methodology

- Use the same input image(s), preprocessing, and output postprocessing for every run.
- Warm up inference before timing (JIT/kernel initialization and allocator effects).
- Record number of runs, average latency, p95 latency, throughput, peak memory, and accuracy where applicable.
- Time preprocessing, model inference, and postprocessing separately where practical.
- Record hardware, OS, Python/library versions, model version, and input resolution with every result.
- For quantization, compare both speed and accuracy against the FP32 model on the same test set.
- Never fill tables with estimated or copied numbers; mark unmeasured fields as `TBD`.

## Planned hardware/software configuration record

| Field | Value |
| --- | --- |
| Dev laptop CPU / RAM | Intel i7-1165G7, 16 GB (confirmed) |
| Dev laptop GPU | Intel Iris Xe (no CUDA) |
| Training laptop GPU / RAM | RTX GPU, 16 GB system RAM |
| Raspberry Pi 4 | 4 GB RAM (OS version and thermals TBD) |
| Python / PyTorch / ONNX Runtime versions | TBD |
| Dataset version and split | DeepPCB upstream clone; official 1000/500 split (group overlap noted); final policy TBD |
| Input resolution | 640×640 test/template pairs |

## Planned comparisons

- Classical CV baseline vs. trained model (qualitative + basic metrics).
- PyTorch vs. ONNX Runtime prediction agreement.
- FP32 vs. INT8 on x86 CPU and Raspberry Pi CPU.

## Current evidence

The differencing baseline has been evaluated on all 500 official test images: precision 0.4208, recall 0.9197, F1 0.5774. The dilation parameter was chosen on a 100-image training subset first. See [results.md](results.md) and [baseline_metrics.json](../benchmarks/baseline_metrics.json).
