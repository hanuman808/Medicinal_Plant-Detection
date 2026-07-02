import imagehash
from PIL import Image
import os

hashes = {}

for root, dirs, files in os.walk("dataset"):
    for file in files:

        path = os.path.join(root,file)

        try:
            h = str(
                imagehash.average_hash(
                    Image.open(path)
                )
            )

            if h in hashes:

                print("Duplicate:", path)
                os.remove(path)

            else:
                hashes[h] = path

        except:
            pass

print("Duplicate cleanup complete")