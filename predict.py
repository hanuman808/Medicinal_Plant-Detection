import torch
import json
from PIL import Image
from torchvision import transforms
from model import get_model

device = "cuda" if torch.cuda.is_available() else "cpu"

# Load classes
with open("classes.json") as f:
    classes = json.load(f)

# Load model
model = get_model(len(classes))
model.load_state_dict(torch.load("best_model.pth", map_location=device))
model.to(device)
model.eval()

# Image transform (same as training)
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
])

def predict(image_path):
    image = Image.open(image_path).convert("RGB")
    image = transform(image).unsqueeze(0).to(device)

    with torch.no_grad():
        outputs = model(image)
        _, predicted = torch.max(outputs, 1)

    return classes[predicted.item()]

# Test
print(predict("test.jpg"))