from PIL import Image
import os

dataset = r"D:\Projects\AI_Project\dataset"

converted = 0

for root, dirs, files in os.walk(dataset):
    for file in files:
        if file.lower().endswith(".jfif"):
            old_path = os.path.join(root, file)

            try:
                img = Image.open(old_path)

                new_path = os.path.splitext(old_path)[0] + ".jpg"

                img.convert("RGB").save(new_path, "JPEG")

                os.remove(old_path)

                converted += 1
                print("Converted:", old_path)

            except Exception as e:
                print("Failed:", old_path, e)

print("\nTotal converted:", converted)