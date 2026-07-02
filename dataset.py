"""
dataset.py — Memory-safe data loading for large plant dataset
Fixed for:
✔ Windows multiprocessing
✔ PIL transparency issue
✔ pin_memory warning
✔ Stable + optimized loading
"""

import torch
from torchvision import datasets, transforms
from torch.utils.data import DataLoader, random_split, Subset


# ─────────────────────────────────────────────
# 🔥 TRANSFORMS (FIXED + OPTIMIZED)
# ─────────────────────────────────────────────

TRAIN_TRANSFORMS = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.RandomResizedCrop(224, scale=(0.7, 1.0)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomVerticalFlip(),
    transforms.RandomRotation(30),
    transforms.ColorJitter(
        brightness=0.3, contrast=0.3,
        saturation=0.2, hue=0.05
    ),
    transforms.GaussianBlur(kernel_size=3, sigma=(0.1, 1.5)),

    transforms.Lambda(lambda img: img.convert("RGB")),  # 🔥 FIX

    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    ),
])

VAL_TEST_TRANSFORMS = transforms.Compose([
    transforms.Resize((224, 224)),

    transforms.Lambda(lambda img: img.convert("RGB")),  # 🔥 FIX

    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    ),
])


# ─────────────────────────────────────────────
# 🚀 DATA LOADER FUNCTION
# ─────────────────────────────────────────────

def get_data_loaders(
    data_dir,
    batch_size=32,
    num_workers=0,  # 🔥 Windows SAFE default
    train_split=0.75,
    val_split=0.15
):
    """
    Loads dataset safely (disk streaming)
    Returns: train_loader, val_loader, test_loader, class_names
    """

    # Load dataset (no transform initially)
    full_dataset = datasets.ImageFolder(data_dir)
    class_names = full_dataset.classes

    # Dataset split
    n = len(full_dataset)
    n_train = int(n * train_split)
    n_val = int(n * val_split)
    n_test = n - n_train - n_val

    train_ds, val_ds, test_ds = random_split(
        full_dataset, [n_train, n_val, n_test]
    )

    # Apply transforms properly
    train_dataset = datasets.ImageFolder(
        data_dir, transform=TRAIN_TRANSFORMS
    )
    val_dataset = datasets.ImageFolder(
        data_dir, transform=VAL_TEST_TRANSFORMS
    )
    test_dataset = datasets.ImageFolder(
        data_dir, transform=VAL_TEST_TRANSFORMS
    )

    train_ds_final = Subset(train_dataset, train_ds.indices)
    val_ds_final = Subset(val_dataset, val_ds.indices)
    test_ds_final = Subset(test_dataset, test_ds.indices)

    # 🔥 Smart pin_memory
    pin_memory = torch.cuda.is_available()

    # DataLoaders
    train_loader = DataLoader(
        train_ds_final,
        batch_size=batch_size,
        shuffle=True,
        num_workers=num_workers,
        pin_memory=pin_memory,
        persistent_workers=False  # 🔥 Windows fix
    )

    val_loader = DataLoader(
        val_ds_final,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=pin_memory,
        persistent_workers=False
    )

    test_loader = DataLoader(
        test_ds_final,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=pin_memory,
        persistent_workers=False
    )

    print(f"📦 Dataset split → Train: {len(train_ds_final)} | "
          f"Val: {len(val_ds_final)} | Test: {len(test_ds_final)}")
    print(f"🌿 Classes ({len(class_names)}): {class_names[:8]} ...")

    return train_loader, val_loader, test_loader, class_names