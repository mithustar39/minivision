"""Evaluate the OpenCV baseline on the official DeepPCB test split."""

import argparse
import json
from pathlib import Path

import cv2

from cv_baseline import find_defects


def load_split(root, split_file):
    """Return (test image, annotation) pairs with corrected image paths."""
    samples = []
    for line in (root / split_file).read_text().splitlines():
        if not line.strip():
            continue
        image, annotation = line.split()
        test_path = root / Path(image).with_name(Path(image).stem + "_test.jpg")
        samples.append((test_path, root / annotation))
    return samples


def read_boxes(path):
    """Read whitespace-separated boxes: x1 y1 x2 y2 class_id."""
    boxes = []
    for line in path.read_text().splitlines():
        x1, y1, x2, y2, _ = map(int, line.split())
        boxes.append((x1, y1, x2, y2))
    return boxes


def intersection_over_union(a, b):
    """Overlap area divided by combined area of two boxes."""
    x1 = max(a[0], b[0])
    y1 = max(a[1], b[1])
    x2 = min(a[2], b[2])
    y2 = min(a[3], b[3])
    if x2 <= x1 or y2 <= y1:
        return 0.0

    intersection = (x2 - x1) * (y2 - y1)
    area_a = (a[2] - a[0]) * (a[3] - a[1])
    area_b = (b[2] - b[0]) * (b[3] - b[1])
    return intersection / (area_a + area_b - intersection)


def count_matches(predictions, truths, iou_threshold):
    """Greedily pair predictions with truths; each truth can be used once."""
    unmatched = list(truths)
    true_positives = 0

    for prediction in predictions:
        best_index = None
        best_overlap = 0.0
        for index, truth in enumerate(unmatched):
            overlap = intersection_over_union(prediction, truth)
            if overlap > best_overlap:
                best_overlap = overlap
                best_index = index

        if best_index is not None and best_overlap >= iou_threshold:
            true_positives += 1
            unmatched.pop(best_index)

    return true_positives, len(predictions) - true_positives, len(unmatched)


def ratio(numerator, denominator):
    return numerator / denominator if denominator else 0.0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data-root",
        type=Path,
        default=Path("data/deeppcb/upstream/PCBData"),
    )
    parser.add_argument("--split", default="test.txt")
    parser.add_argument("--limit", type=int)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("benchmarks/baseline_metrics.json"),
    )
    parser.add_argument("--threshold", type=int, default=50)
    parser.add_argument("--min-area", type=int, default=50)
    parser.add_argument("--dilate", type=int, default=3)
    parser.add_argument("--iou", type=float, default=0.33)
    args = parser.parse_args()

    samples = load_split(args.data_root, args.split)
    if args.limit is not None:
        samples = samples[: args.limit]
    totals = {"true_positives": 0, "false_positives": 0, "false_negatives": 0}

    for test_path, annotation_path in samples:
        test_color = cv2.imread(str(test_path), cv2.IMREAD_COLOR)
        test_gray = cv2.cvtColor(test_color, cv2.COLOR_BGR2GRAY)
        template_name = test_path.name.replace("_test.jpg", "_temp.jpg")
        template_path = test_path.with_name(template_name)
        template_gray = cv2.imread(str(template_path), cv2.IMREAD_GRAYSCALE)

        predictions = find_defects(
            test_gray, template_gray, args.threshold, args.min_area, args.dilate
        )
        truths = read_boxes(annotation_path)
        tp, fp, fn = count_matches(predictions, truths, args.iou)

        totals["true_positives"] += tp
        totals["false_positives"] += fp
        totals["false_negatives"] += fn

    tp = totals["true_positives"]
    fp = totals["false_positives"]
    fn = totals["false_negatives"]
    precision = ratio(tp, tp + fp)
    recall = ratio(tp, tp + fn)
    f1 = ratio(2 * precision * recall, precision + recall)

    results = {
        "split": f"{args.split} ({len(samples)} images)",
        "ground_truth_boxes": tp + fn,
        "predicted_boxes": tp + fp,
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "parameters": {
            "threshold": args.threshold,
            "min_area": args.min_area,
            "dilation": args.dilate,
            "iou_threshold": args.iou,
        },
        "notes": "Box-level matching only; the baseline does not predict defect classes.",
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
