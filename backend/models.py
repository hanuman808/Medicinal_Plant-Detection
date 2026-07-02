"""
models.py — Three complementary backbone models for ensemble

WHY THESE THREE COMPLEMENT ResNet-18:

┌────────────────────┬──────────────────────────────────────────────────────┐
│ ResNet-18          │ YOUR BASE. Residual connections, good at local        │
│ (your existing)    │ textures like leaf edges, surface patterns.           │
├────────────────────┼──────────────────────────────────────────────────────┤
│ EfficientNet-B3    │ Compound scaling (width+depth+resolution). Much       │
│ (NEW)              │ higher accuracy than ResNet-18 at ~similar FLOPS.     │
│                    │ Different receptive fields → sees patterns ResNet     │
│                    │ misses (mid-scale venation structure).                │
├────────────────────┼──────────────────────────────────────────────────────┤
│ MobileNetV3-Large  │ Depthwise separable convolutions, Squeeze-Excitation  │
│ (NEW)              │ channel attention. SE blocks learn WHICH channels     │
│                    │ (colour, texture cues) matter most per class — very   │
│                    │ useful for leaf colour/hue differences between         │
│                    │ medicinal species.                                    │
└────────────────────┴──────────────────────────────────────────────────────┘

Ensemble benefit: each model makes *different* errors.
Averaging/weighting them reduces overall error substantially.
"""

import torch
import torch.nn as nn
from torchvision import models


# ─────────────────────────────────────────────
# Shared head builder
# ─────────────────────────────────────────────
def _make_head(in_features: int, num_classes: int, dropout: float = 0.4) -> nn.Sequential:
    return nn.Sequential(
        nn.Linear(in_features, 512),
        nn.ReLU(inplace=True),
        nn.BatchNorm1d(512),
        nn.Dropout(dropout),
        nn.Linear(512, 256),
        nn.ReLU(inplace=True),
        nn.Dropout(dropout * 0.5),
        nn.Linear(256, num_classes),
    )


# ─────────────────────────────────────────────
# Model 1: ResNet-18  (your existing, upgraded head)
# ─────────────────────────────────────────────
def get_resnet18(num_classes: int, pretrained: bool = True) -> nn.Module:
    weights = models.ResNet18_Weights.DEFAULT if pretrained else None
    m = models.resnet18(weights=weights)
    # Freeze all except last residual block + fc
    for name, param in m.named_parameters():
        if not (name.startswith("layer4") or name.startswith("fc")):
            param.requires_grad = False
    m.fc = _make_head(m.fc.in_features, num_classes)
    return m


# ─────────────────────────────────────────────
# Model 2: EfficientNet-B3
# ─────────────────────────────────────────────
def get_efficientnet_b3(num_classes: int, pretrained: bool = True) -> nn.Module:
    weights = models.EfficientNet_B3_Weights.DEFAULT if pretrained else None
    m = models.efficientnet_b3(weights=weights)
    # Freeze all feature layers, unfreeze last 2 MBConv blocks
    features = list(m.features.children())
    for block in features[:-2]:
        for param in block.parameters():
            param.requires_grad = False
    in_features = m.classifier[1].in_features
    m.classifier = _make_head(in_features, num_classes)
    return m


# ─────────────────────────────────────────────
# Model 3: MobileNetV3-Large
# ─────────────────────────────────────────────
def get_mobilenet_v3(num_classes: int, pretrained: bool = True) -> nn.Module:
    weights = models.MobileNet_V3_Large_Weights.DEFAULT if pretrained else None
    m = models.mobilenet_v3_large(weights=weights)
    # Freeze backbone, keep classifier trainable
    for param in m.features.parameters():
        param.requires_grad = False
    # Unfreeze last 3 feature blocks
    feat_blocks = list(m.features.children())
    for block in feat_blocks[-3:]:
        for param in block.parameters():
            param.requires_grad = True
    in_features = m.classifier[0].in_features
    m.classifier = _make_head(in_features, num_classes)
    return m


# ─────────────────────────────────────────────
# Ensemble: Weighted Soft Voting  ← CHOSEN STRATEGY
# ─────────────────────────────────────────────
"""
WHY WEIGHTED SOFT VOTING (not simple average, not stacking)?

• Simple average   → assumes all models equally good (they aren't)
• Stacking         → requires separate hold-out fold for meta-features,
                     adds complexity & more data requirements
• Weighted voting  → tiny learnable weight vector (3 scalars) picks the
                     best blend of the three softmax outputs.
                     Fast to train, interpretable, robust for plant classification
                     where model strengths differ by species group.
"""

class WeightedEnsemble(nn.Module):
    """
    Combines K models via learnable per-model weights.
    Final prediction = softmax( Σ w_i * logits_i )
    Weights are passed through softmax so they sum to 1 and stay positive.
    """

    def __init__(self, models_list: list[nn.Module], num_classes: int):
        super().__init__()
        self.models  = nn.ModuleList(models_list)
        # One learnable scalar weight per model, initialised equally
        self.weights = nn.Parameter(torch.ones(len(models_list)))
        self.num_models = len(models_list)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # Normalise weights to sum to 1 (no negative weights)
        w = torch.softmax(self.weights, dim=0)          # (K,)

        logits_list = [m(x) for m in self.models]       # K × (B, C)
        stacked     = torch.stack(logits_list, dim=0)   # (K, B, C)

        # Weighted sum: einsum 'k,kbc->bc'
        out = torch.einsum("k,kbc->bc", w, stacked)
        return out

    @property
    def model_weights(self) -> dict:
        w = torch.softmax(self.weights, dim=0).detach().cpu()
        names = ["resnet18", "efficientnet_b3", "mobilenet_v3"]
        return {n: round(float(v), 4) for n, v in zip(names, w)}
