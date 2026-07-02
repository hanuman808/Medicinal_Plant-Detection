import os

dataset = r"D:\Projects\AI_Project\dataset"

classes = []

for cls in os.listdir(dataset):
    path = os.path.join(dataset, cls)

    if os.path.isdir(path):
        classes.append(cls)

print("Total classes:", len(classes))

for i, cls in enumerate(sorted(classes), 1):
    print(f"{i}. {cls}")