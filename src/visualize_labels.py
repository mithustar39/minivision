"""Draw converted YOLO labels on one image for a visual check."""

import argparse
from pathlib import Path

import cv2

from prepare_data import CLASS_NAMES, IMAGE_SIZE


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("label", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    image = cv2.imread(str(args.image))
    if image is None:
        raise ValueError(f"Could not read {args.image}")

    for line in args.label.read_text().splitlines():
        class_id, x_center, y_center, width, height = line.split()
        class_id = int(class_id)
        x_center = float(x_center) * IMAGE_SIZE
        y_center = float(y_center) * IMAGE_SIZE
        width = float(width) * IMAGE_SIZE
        height = float(height) * IMAGE_SIZE
        x1 = round(x_center - width / 2)
        y1 = round(y_center - height / 2)
        x2 = round(x_center + width / 2)
        y2 = round(y_center + height / 2)

        cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(
            image,
            CLASS_NAMES[class_id],
            (x1, max(y1 - 5, 12)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.4,
            (0, 255, 0),
            1,
            cv2.LINE_AA,
        )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(args.output), image)
    print(f"wrote {args.output}")


if __name__ == "__main__":
    main()
