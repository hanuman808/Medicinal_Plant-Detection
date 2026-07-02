from PIL import Image
import os

dataset = "dataset"

for root, dirs, files in os.walk(dataset):
    for file in files:

        path = os.path.join(root,file)

        try:
            img = Image.open(path)

            if img.mode != "RGB":

                img = img.convert("RGB")
                img.save(path)

        except:
            pass

print("Done")