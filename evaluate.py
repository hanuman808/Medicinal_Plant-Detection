"""
evaluate.py — Full evaluation: accuracy, precision, recall, F1, confusion matrix
"""

import os
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import torch
from torch.cuda.amp import autocast
from sklearn.metrics import (
    classification_report, confusion_matrix,
    accuracy_score, precision_score, recall_score, f1_score,
)


@torch.no_grad()
def collect_predictions(model, loader, device):
    """Return (y_true, y_pred) numpy arrays from a DataLoader."""
    model.eval()
    all_true, all_pred = [], []
    for images, labels in loader:
        images = images.to(device, non_blocking=True)
        with autocast():
            logits = model(images)
        preds = logits.argmax(dim=1).cpu().numpy()
        all_pred.extend(preds)
        all_true.extend(labels.numpy())
    return np.array(all_true), np.array(all_pred)


def full_evaluation(model, loader, class_names, model_name, device, save_dir="."):
    print(f"\n{'─'*60}")
    print(f"  Evaluation → {model_name}")
    print(f"{'─'*60}")

    y_true, y_pred = collect_predictions(model, loader, device)

    acc  = accuracy_score(y_true, y_pred)
    prec = precision_score(y_true, y_pred, average="weighted", zero_division=0)
    rec  = recall_score(y_true, y_pred,    average="weighted", zero_division=0)
    f1   = f1_score(y_true, y_pred,        average="weighted", zero_division=0)

    print(f"  Accuracy  : {acc:.4f}")
    print(f"  Precision : {prec:.4f}")
    print(f"  Recall    : {rec:.4f}")
    print(f"  F1-Score  : {f1:.4f}\n")
    print(classification_report(y_true, y_pred, target_names=class_names,
                                zero_division=0))

    # Confusion matrix
    cm = confusion_matrix(y_true, y_pred)
    fig_h = max(8, len(class_names) // 2)
    fig, ax = plt.subplots(figsize=(fig_h + 2, fig_h))
    sns.heatmap(
        cm,
        annot=(len(class_names) <= 30),
        fmt="d",
        cmap="YlOrRd",
        xticklabels=class_names,
        yticklabels=class_names,
        ax=ax,
        linewidths=0.4,
    )
    ax.set_title(f"Confusion Matrix — {model_name}", fontsize=13, fontweight="bold")
    ax.set_xlabel("Predicted", fontsize=11)
    ax.set_ylabel("True", fontsize=11)
    plt.xticks(rotation=45, ha="right", fontsize=7)
    plt.yticks(rotation=0, fontsize=7)
    plt.tight_layout()
    cm_path = os.path.join(save_dir, f"cm_{model_name.replace(' ', '_')}.png")
    plt.savefig(cm_path, dpi=150)
    plt.show()
    print(f"  📊 Confusion matrix saved → {cm_path}")

    return {"accuracy": acc, "precision": prec, "recall": rec, "f1": f1}


def plot_training_histories(histories: dict, save_dir: str = "."):
    """Plot accuracy & loss curves for all models side-by-side."""
    n = len(histories)
    fig, axes = plt.subplots(2, n, figsize=(6 * n, 9))
    colors = ["#4C72B0", "#DD8452", "#55A868"]

    for col, (name, hist) in enumerate(histories.items()):
        color = colors[col % len(colors)]
        epochs = range(1, len(hist["train_acc"]) + 1)

        # Accuracy
        ax = axes[0, col] if n > 1 else axes[0]
        ax.plot(epochs, hist["train_acc"], label="Train",
                color=color, linewidth=2)
        ax.plot(epochs, hist["val_acc"], label="Val",
                color=color, linestyle="--", linewidth=2)
        ax.set_title(f"{name}", fontsize=11, fontweight="bold")
        ax.set_ylabel("Accuracy"); ax.legend(); ax.grid(alpha=0.3)

        # Loss
        ax = axes[1, col] if n > 1 else axes[1]
        ax.plot(epochs, hist["train_loss"], color=color, linewidth=2)
        ax.plot(epochs, hist["val_loss"], color=color, linestyle="--", linewidth=2)
        ax.set_ylabel("Loss"); ax.set_xlabel("Epoch"); ax.grid(alpha=0.3)

    plt.suptitle("Training History — All Models", fontsize=14, fontweight="bold")
    plt.tight_layout()
    path = os.path.join(save_dir, "training_history.png")
    plt.savefig(path, dpi=150)
    plt.show()


def plot_metrics_comparison(results: dict, save_dir: str = "."):
    metrics     = ["accuracy", "precision", "recall", "f1"]
    model_names = list(results.keys())
    x     = np.arange(len(metrics))
    width = 0.8 / len(model_names)
    colors = ["#4C72B0", "#DD8452", "#55A868", "#C44E52"]

    fig, ax = plt.subplots(figsize=(12, 6))
    for i, (name, color) in enumerate(zip(model_names, colors)):
        vals = [results[name][m] for m in metrics]
        bars = ax.bar(x + i * width, vals, width,
                      label=name, color=color, alpha=0.87)
        for bar in bars:
            ax.text(bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + 0.005,
                    f"{bar.get_height():.3f}",
                    ha="center", va="bottom", fontsize=8)

    ax.set_xticks(x + width * (len(model_names) - 1) / 2)
    ax.set_xticklabels([m.title() for m in metrics], fontsize=11)
    ax.set_ylim(0, 1.08)
    ax.set_ylabel("Score", fontsize=12)
    ax.set_title("Model Comparison — Test-Set Metrics", fontsize=14, fontweight="bold")
    ax.legend(fontsize=9); ax.grid(axis="y", linestyle="--", alpha=0.4)
    plt.tight_layout()
    path = os.path.join(save_dir, "metrics_comparison.png")
    plt.savefig(path, dpi=150)
    plt.show()
