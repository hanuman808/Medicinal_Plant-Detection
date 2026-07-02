from PIL import Image
import os

dataset_path = "dataset"

corrupt_files = []

for root, dirs, files in os.walk(dataset_path):
    for file in files:
        if file.lower().endswith((".jpg", ".jpeg", ".png")):
            file_path = os.path.join(root, file)
            try:
                img = Image.open(file_path)
                img.verify()
            except:
                corrupt_files.append(file_path)

# Delete corrupt files
for file in corrupt_files:
    print("Removing:", file)
    os.remove(file)

print("Done. Removed", len(corrupt_files), "corrupt images.")