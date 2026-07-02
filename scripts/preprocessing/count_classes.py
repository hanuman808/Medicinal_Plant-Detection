import os

dataset = r"D:\Projects\AI_Project\dataset"

for cls in sorted(os.listdir(dataset)):
    path = os.path.join(dataset, cls)

    if os.path.isdir(path):
        count = len([
            f for f in os.listdir(path)
            if f.lower().endswith(
                (".jpg", ".jpeg", ".png", ".webp")
            )
        ])

        print(f"{cls}: {count}")