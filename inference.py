# """
# inference.py — Run ensemble prediction on a single image

# Usage:
#     python inference.py --image path/to/leaf.jpg
# """

# import argparse
# import json
# import torch
# from PIL import Image
# from torchvision import transforms

# from models import get_resnet18, get_efficientnet_b3, get_mobilenet_v3, WeightedEnsemble

# SAVE_DIR = "ensemble_output"

# VAL_TRANSFORM = transforms.Compose([
#     transforms.Resize((224, 224)),
#     transforms.ToTensor(),
#     transforms.Normalize([0.485, 0.456, 0.406],
#                          [0.229, 0.224, 0.225]),
# ])


# def load_ensemble(save_dir, device):
#     with open(f"{save_dir}/classes.json") as f:
#         class_names = json.load(f)
#     num_classes = len(class_names)

#     resnet    = get_resnet18(num_classes, pretrained=False).to(device)
#     effnet    = get_efficientnet_b3(num_classes, pretrained=False).to(device)
#     mobilenet = get_mobilenet_v3(num_classes, pretrained=False).to(device)

#     resnet.load_state_dict(
#         torch.load(f"{save_dir}/resnet18_best.pth", map_location=device))
#     effnet.load_state_dict(
#         torch.load(f"{save_dir}/efficientnet_b3_best.pth", map_location=device))
#     mobilenet.load_state_dict(
#         torch.load(f"{save_dir}/mobilenet_v3_best.pth", map_location=device))

#     ensemble = WeightedEnsemble([resnet, effnet, mobilenet], num_classes).to(device)
#     ensemble.load_state_dict(
#         torch.load(f"{save_dir}/ensemble_best.pth", map_location=device))
#     ensemble.eval()

#     return ensemble, class_names


# @torch.no_grad()
# def predict(image_path, ensemble, class_names, device, top_k=5):
#     img  = Image.open(image_path).convert("RGB")
#     inp  = VAL_TRANSFORM(img).unsqueeze(0).to(device)
#     logits = ensemble(inp)[0]
#     probs  = torch.softmax(logits, dim=0)
#     top_probs, top_idx = probs.topk(top_k)

#     print(f"\n🌿 Prediction for: {image_path}")
#     print(f"{'─'*40}")
#     for rank, (prob, idx) in enumerate(zip(top_probs, top_idx), 1):
#         print(f"  {rank}. {class_names[idx]:<30} {prob.item()*100:.2f}%")
#     print(f"{'─'*40}")
#     print(f"  ✅ Predicted: {class_names[top_idx[0].item()]}")
#     return class_names[top_idx[0].item()]


# if __name__ == "__main__":
#     parser = argparse.ArgumentParser()
#     parser.add_argument("--image", required=True, help="Path to leaf image")
#     parser.add_argument("--save_dir", default=SAVE_DIR)
#     args = parser.parse_args()

#     device   = "cuda" if torch.cuda.is_available() else "cpu"
#     model, class_names = load_ensemble(args.save_dir, device)
#     predict(args.image, model, class_names, device)

"""
inference.py — Run ensemble prediction on a single image

Usage:
    python inference.py --image path/to/leaf.jpg
"""

import argparse
import json
import torch
from PIL import Image
from torchvision import transforms

from models import (
    get_resnet18,
    get_efficientnet_b3,
    get_mobilenet_v3,
    WeightedEnsemble
)

SAVE_DIR = "ensemble_output"

VAL_TRANSFORM = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        [0.485, 0.456, 0.406],
        [0.229, 0.224, 0.225]
    ),
])


def load_ensemble(save_dir, device):
    with open(f"{save_dir}/classes.json") as f:
        class_names = json.load(f)

    num_classes = len(class_names)

    resnet = get_resnet18(
        num_classes,
        pretrained=False
    ).to(device)

    effnet = get_efficientnet_b3(
        num_classes,
        pretrained=False
    ).to(device)

    mobilenet = get_mobilenet_v3(
        num_classes,
        pretrained=False
    ).to(device)

    resnet.load_state_dict(
        torch.load(
            f"{save_dir}/resnet18_best.pth",
            map_location=device
        )
    )

    effnet.load_state_dict(
        torch.load(
            f"{save_dir}/efficientnet_b3_best.pth",
            map_location=device
        )
    )

    mobilenet.load_state_dict(
        torch.load(
            f"{save_dir}/mobilenet_v3_best.pth",
            map_location=device
        )
    )

    ensemble = WeightedEnsemble(
        [resnet, effnet, mobilenet],
        num_classes
    ).to(device)

    ensemble.load_state_dict(
        torch.load(
            f"{save_dir}/ensemble_best.pth",
            map_location=device
        )
    )

    ensemble.eval()

    return ensemble, class_names


@torch.no_grad()
def predict(image_path, ensemble, class_names, device, top_k=5):

    img = Image.open(image_path).convert("RGB")
    inp = VAL_TRANSFORM(img).unsqueeze(0).to(device)

    logits = ensemble(inp)[0]
    probs = torch.softmax(logits, dim=0)

    top_probs, top_idx = probs.topk(top_k)

    # -------------------------------
    # Confidence check
    # -------------------------------
    best_confidence = top_probs[0].item()
    second_confidence = top_probs[1].item()

    best_class = class_names[top_idx[0].item()]

    print(f"\n🌿 Prediction for: {image_path}")
    print(f"{'─'*50}")

    for rank, (prob, idx) in enumerate(
        zip(top_probs, top_idx), 1
    ):
        print(
            f"  {rank}. "
            f"{class_names[idx]:<30} "
            f"{prob.item()*100:.2f}%"
        )

    print(f"{'─'*50}")

    # Reject uncertain predictions
    if best_confidence < 0.80 or (
        best_confidence - second_confidence
    ) < 0.10:

        print("⚠️ Unable to identify the plant confidently.")
        print(f"Confidence: {best_confidence*100:.2f}%")

        print("\nPossible reasons:")
        print("- Image is blurry")
        print("- Leaf is partially visible")
        print("- Multiple plants are present")
        print("- Plant is not in the HerbAI database")
        print("- Poor lighting/background")

        return None

    print(f"✅ Predicted: {best_class}")
    print(f"📊 Confidence: {best_confidence*100:.2f}%")

    return best_class


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--image",
        required=True,
        help="Path to leaf image"
    )

    parser.add_argument(
        "--save_dir",
        default=SAVE_DIR
    )

    args = parser.parse_args()

    device = (
        "cuda"
        if torch.cuda.is_available()
        else "cpu"
    )

    model, class_names = load_ensemble(
        args.save_dir,
        device
    )

    predict(
        args.image,
        model,
        class_names,
        device
    )