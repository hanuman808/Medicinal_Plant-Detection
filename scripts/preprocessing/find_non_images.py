import os

dataset = r"D:\Projects\AI_Project\dataset"

print("Scanning:", dataset)

for root, dirs, files in os.walk(dataset):
    for f in files:
        if not f.lower().endswith(
            (".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp")
        ):
            print(os.path.join(root, f))