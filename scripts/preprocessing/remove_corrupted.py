from PIL import Image
import os

dataset = "dataset"

removed = 0

for root, dirs, files in os.walk(dataset):
    for file in files:

        path = os.path.join(root,file)

        try:
            img = Image.open(path)
            img.verify()

        except Exception:
            print("Removing:", path)
            os.remove(path)
            removed += 1

print("Removed:", removed)