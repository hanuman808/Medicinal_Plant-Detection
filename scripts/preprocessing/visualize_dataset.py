import os
import random
import matplotlib.pyplot as plt
from PIL import Image

# Find project root automatically
BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

dataset = os.path.join(BASE_DIR, "dataset")

print("Dataset path:", dataset)
print("Exists:", os.path.exists(dataset))

if not os.path.exists(dataset):
    raise FileNotFoundError(
        f"Dataset folder not found:\n{dataset}"
    )

# Get all class folders
classes = sorted([
    cls for cls in os.listdir(dataset)
    if os.path.isdir(os.path.join(dataset, cls))
])

print(f"Total classes found: {len(classes)}")

# Number of classes to visualize
num_classes = min(9, len(classes))

selected_classes = random.sample(classes, num_classes)

plt.figure(figsize=(12, 12))

for i, cls in enumerate(selected_classes, 1):

    class_path = os.path.join(dataset, cls)

    images = [
        f for f in os.listdir(class_path)
        if f.lower().endswith(
            (".jpg", ".jpeg", ".png", ".webp")
        )
    ]

    if not images:
        continue

    img_file = random.choice(images)

    img_path = os.path.join(class_path, img_file)                    

    try:
        img = Image.open(img_path)

        plt.subplot(3, 3, i)
        plt.imshow(img)
        plt.title(cls, fontsize=8)
        plt.axis("off")

    except Exception as e:
        print(f"Error loading {img_path}: {e}")

plt.tight_layout()
plt.show()