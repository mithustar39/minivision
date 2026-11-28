"""Prepare 4-fold group splits and YOLO-format labels from DeepPCB."""

import argparse
import shutil
from pathlib import Path

FOLD_GROUPS = {
    1: ["group20085", "group90100"],
    2: ["group00041", "group77000"],
    3: ["group13000", "group44000", "group50600"],
    4: ["group12100", "group92000", "group12000", "group12300"],
}
CLASS_NAMES = ["open", "short", "mousebite", "spur", "copper", "pin-hole"]
IMAGE_SIZE = 640


def load_samples(root):
    """Load all 1,500 pairs with corrected image names."""
    samples = []
    for split_file in ("trainval.txt", "test.txt"):
        for line in (root / split_file).read_text().splitlines():
            if not line.strip():
                continue
            image, annotation = line.split()
            group = image.split("/")[0]
            image_id = Path(image).stem
            image_dir = root / Path(image).parent
            samples.append(
                {
                    "group": group,
                    "id": image_id,
                    "test": image_dir / f"{image_id}_test.jpg",
                    "annotation": root / annotation,
                }
            )
    return samples


def validate(samples):
    ids = [sample["id"] for sample in samples]
    if len(samples) != 1500 or len(set(ids)) != 1500:
        raise ValueError("Expected 1,500 unique image IDs")
    expected = {group for groups in FOLD_GROUPS.values() for group in groups}
    actual = {sample["group"] for sample in samples}
    if actual != expected:
        raise ValueError(f"Group mismatch: {actual ^ expected}")


def prepare_images_and_labels(samples, images_dir, labels_dir):
    images_dir.mkdir(parents=True, exist_ok=True)
    labels_dir.mkdir(parents=True, exist_ok=True)

    for sample in samples:
        target = images_dir / f"{sample['id']}_test.jpg"
        if not target.exists():
            shutil.copy2(sample["test"], target)

        lines = []
        for line in sample["annotation"].read_text().splitlines():
            x1, y1, x2, y2, kind = map(int, line.split())
            class_id = kind - 1
            x_center = (x1 + x2) / (2 * IMAGE_SIZE)
            y_center = (y1 + y2) / (2 * IMAGE_SIZE)
            width = (x2 - x1) / IMAGE_SIZE
            height = (y2 - y1) / IMAGE_SIZE
            lines.append(
                f"{class_id} {x_center:.6f} {y_center:.6f} "
                f"{width:.6f} {height:.6f}"
            )

        (labels_dir / f"{sample['id']}_test.txt").write_text(
            "\n".join(lines) + "\n"
        )


def write_fold_yamls(samples, images_dir, output_root):
    for fold, groups in FOLD_GROUPS.items():
        train = [s for s in samples if s["group"] not in groups]
        val = [s for s in samples if s["group"] in groups]

        train_paths = [(images_dir / f"{s['id']}_test.jpg").as_posix() for s in train]
        val_paths = [(images_dir / f"{s['id']}_test.jpg").as_posix() for s in val]

        lines = ["train:"]
        lines.extend(f"  - {path}" for path in train_paths)
        lines.append("val:")
        lines.extend(f"  - {path}" for path in val_paths)
        lines.append("names:")
        lines.extend(f"  {index}: {name}" for index, name in enumerate(CLASS_NAMES))

        (output_root / f"fold_{fold}.yaml").write_text("\n".join(lines) + "\n")
        print(f"fold {fold}: {len(train)} train images, {len(val)} validation images")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data-root",
        type=Path,
        default=Path("data/deeppcb/upstream/PCBData"),
    )
    parser.add_argument("--output-root", type=Path, default=Path("data/yolo"))
    args = parser.parse_args()

    samples = load_samples(args.data_root)
    validate(samples)

    images_dir = args.output_root / "images"
    labels_dir = args.output_root / "labels"
    prepare_images_and_labels(samples, images_dir, labels_dir)
    write_fold_yamls(samples, images_dir, args.output_root)

    print(f"prepared {len(samples)} images and labels in {args.output_root}")


if __name__ == "__main__":
    main()
