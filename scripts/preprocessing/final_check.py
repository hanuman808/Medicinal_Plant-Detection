import os
from torchvision.datasets import ImageFolder

BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

dataset_path = os.path.join(BASE_DIR, "dataset")

print("Dataset path:", dataset_path)
print("Exists:", os.path.exists(dataset_path))

dataset = ImageFolder(dataset_path)

print("Number of classes:", len(dataset.classes))
print("\nClasses:")

for i, cls in enumerate(dataset.classes, 1):
    print(f"{i}. {cls}")