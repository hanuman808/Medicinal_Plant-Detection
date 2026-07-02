import os
from pathlib import Path

# Project root
BASE_DIR = Path(__file__).resolve().parents[2]

# Dataset path
DATASET_DIR = BASE_DIR / "dataset"

print("=" * 60)
print("PROJECT ROOT :", BASE_DIR)
print("DATASET PATH :", DATASET_DIR)
print("EXISTS       :", DATASET_DIR.exists())
print("=" * 60)

if not DATASET_DIR.exists():
    print("ERROR: Dataset folder not found!")
    exit()

# Get class folders
classes = sorted([
    d.name
    for d in DATASET_DIR.iterdir()
    if d.is_dir()
])

print(f"\nTOTAL CLASSES FOUND: {len(classes)}")
print("-" * 60)

for i, cls in enumerate(classes, start=1):
    image_count = len([
        f for f in os.listdir(DATASET_DIR / cls)
        if f.lower().endswith(
            (".jpg", ".jpeg", ".png", ".webp", ".bmp")
        )
    ])

    print(f"{i:02d}. {cls:<25} -> {image_count} images")

print("-" * 60)