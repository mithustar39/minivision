"""Classical OpenCV baseline: locate defects by comparing a test image to its template."""

import argparse
from pathlib import Path

import cv2
import numpy as np


def find_defects(test_gray, template_gray, threshold, min_area, dilation=3):
    """Return bounding boxes of regions where the two images differ."""
    difference = cv2.absdiff(test_gray, template_gray)

    _, binary = cv2.threshold(difference, threshold, 255, cv2.THRESH_BINARY)

    kernel = np.ones((3, 3), dtype=np.uint8)
    cleaned = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)
    enlarged = cv2.dilate(cleaned, np.ones((dilation, dilation), dtype=np.uint8))

    contours, _ = cv2.findContours(
        enlarged, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )

    boxes = []
    for contour in contours:
        if cv2.contourArea(contour) < min_area:
            continue
        x, y, width, height = cv2.boundingRect(contour)
        boxes.append((x, y, x + width, y + height))
    return boxes


def read_annotations(path):
    """Read whitespace-separated boxes: x1 y1 x2 y2 class_id."""
    boxes = []
    for line in path.read_text().splitlines():
        x1, y1, x2, y2, _ = map(int, line.split())
        boxes.append((x1, y1, x2, y2))
    return boxes


def draw_boxes(image, boxes, color):
    """Draw boxes on a copy of the image."""
    result = image.copy()
    for x1, y1, x2, y2 in boxes:
        cv2.rectangle(result, (x1, y1), (x2, y2), color, 2)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", type=Path, required=True)
    parser.add_argument("--template", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--annotation", type=Path)
    parser.add_argument("--threshold", type=int, default=50)
    parser.add_argument("--min-area", type=int, default=50)
    parser.add_argument("--dilate", type=int, default=3)
    args = parser.parse_args()

    for path in (args.test, args.template):
        if not path.is_file():
            raise FileNotFoundError(path)

    test_color = cv2.imread(str(args.test), cv2.IMREAD_COLOR)
    test_gray = cv2.cvtColor(test_color, cv2.COLOR_BGR2GRAY)
    template_gray = cv2.imread(str(args.template), cv2.IMREAD_GRAYSCALE)

    boxes = find_defects(
        test_gray, template_gray, args.threshold, args.min_area, args.dilate
    )
    result = test_color
    if args.annotation:
        truth = read_annotations(args.annotation)
        result = draw_boxes(result, truth, (0, 255, 0))
        print(f"ground-truth boxes: {len(truth)}")
    result = draw_boxes(result, boxes, (0, 0, 255))

    args.output.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(args.output), result)

    print(f"found {len(boxes)} candidate regions")
    for box in boxes:
        print("  ", box)
    print(f"saved {args.output}")


if __name__ == "__main__":
    main()
