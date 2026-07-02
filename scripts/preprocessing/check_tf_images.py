import tensorflow as tf
import os

dataset = r"D:\Projects\AI_Project\dataset"

bad = []

for root, dirs, files in os.walk(dataset):
    for file in files:
        if file.lower().endswith(
            (".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp")
        ):
            path = os.path.join(root, file)

            try:
                data = tf.io.read_file(path)
                tf.image.decode_image(data)
            except Exception as e:
                print("\nBAD FILE:")
                print(path)
                print("ERROR:", e)
                bad.append(path)

print("\nTotal bad files:", len(bad))