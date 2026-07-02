import torch.nn as nn
from torchvision.models import resnet18, ResNet18_Weights


def get_model(num_classes):
    # ✅ Use new weights API (fixes warning)
    weights = ResNet18_Weights.DEFAULT
    model = resnet18(weights=weights)

    # 🔒 Freeze backbone
    for param in model.parameters():
        param.requires_grad = False

    # 🎯 Replace final layer
    model.fc = nn.Linear(model.fc.in_features, num_classes)

    return model