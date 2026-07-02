from PIL import Image
import os

dataset = r"D:\Projects\AI_Project\dataset"

bad_files = []

for root, dirs, files in os.walk(dataset):
    for file in files:
        if file.lower().endswith(
            (".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp")
        ):
            path = os.path.join(root, file)

            try:
                with Image.open(path) as img:
                    img.verify()
            except Exception as e:
                bad_files.append(path)
                print(f"BAD: {path}")
                print(f"ERROR: {e}\n")

print("\nTotal bad files:", len(bad_files))