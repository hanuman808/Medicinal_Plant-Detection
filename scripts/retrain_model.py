import json
import os
import random
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import tensorflow as tf

SEED = 42

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))
from plant_model_arch import IMG_SIZE, build_plant_classifier  # noqa: E402
BATCH_SIZE = 32
EPOCHS_HEAD = 6
EPOCHS_FINE = 4
TRAIN_SPLIT = 0.7
VAL_SPLIT = 0.15
TEST_SPLIT = 0.15

DATASET_DIR = BASE_DIR / "dataset"
MODEL_DIR = BASE_DIR / "model"
# NumPy pickle of weight tensors — Keras load_weights() fails on this EfficientNet build.
WEIGHTS_FINAL = MODEL_DIR / "plant_classifier_weights.npy"
WEIGHTS_PATH = MODEL_DIR / "best.weights.h5"
CLASSES_PATH = MODEL_DIR / "classes.json"
EVAL_PATH = MODEL_DIR / "eval_report.json"

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

# Merge typo/duplicate folders into one canonical label.
ALIAS_TO_CANONICAL = {
    "Aloevera": "Aloe vera",
    "Amruta_Balli": "Amruta Balli",
    "Amruthaballi": "Amruta Balli",
    "Bhrami": "Brahmi",
    "Curry": "Curry Leaf",
    "Curry_Leaf": "Curry Leaf",
    "Doddpathre": "Doddapatre",
    "Gauva": "Guava",
    "Lemon_grass": "Lemon grass",
    "Lemongrass": "Lemon grass",
    "Malabar_Nut": "Malabar Nut",
    "Malabar_Spinach": "Malabar Spinach",
    "Nagadali": "Common rue",
    "Palak(Spinach)": "Spinach",
    "Pappaya": "Papaya",
    "Pomoegranate": "Pomegranate",
    "Spinach1": "Spinach",
    "Tulasi": "Tulsi",
    "Wood_sorel": "Wood sorrel",
    "ashoka": "Ashoka",
}


def canonicalize_label(raw_name: str) -> str:
    normalized = raw_name.replace("_", " ").strip()
    normalized = ALIAS_TO_CANONICAL.get(raw_name, ALIAS_TO_CANONICAL.get(normalized, normalized))
    return " ".join(token.capitalize() for token in normalized.split())


def collect_samples():
    if not DATASET_DIR.exists():
        raise FileNotFoundError(f"Dataset folder not found: {DATASET_DIR}")

    by_class = defaultdict(list)
    for class_dir in DATASET_DIR.iterdir():
        if not class_dir.is_dir():
            continue
        canonical = canonicalize_label(class_dir.name)
        for fp in class_dir.rglob("*"):
            if fp.suffix.lower() in IMAGE_EXTS and fp.is_file():
                by_class[canonical].append(str(fp))

    filtered = {k: v for k, v in by_class.items() if len(v) >= 5}
    dropped = {k: len(v) for k, v in by_class.items() if len(v) < 5}

    if dropped:
        print("Skipping classes with <5 images:", dropped)
    if len(filtered) < 2:
        raise RuntimeError("Need at least 2 classes with >=5 images for training.")
    return filtered


def split_per_class(by_class):
    train_items, val_items, test_items = [], [], []

    for label, paths in by_class.items():
        random.Random(SEED).shuffle(paths)
        n = len(paths)
        n_train = int(n * TRAIN_SPLIT)
        n_val = int(n * VAL_SPLIT)
        n_test = n - n_train - n_val

        if n_train < 1:
            n_train = 1
        if n_val < 1 and n >= 3:
            n_val = 1
        if n_test < 1 and n >= 3:
            n_test = 1

        # Re-adjust if rounding over-allocates
        while n_train + n_val + n_test > n:
            if n_train >= n_val and n_train >= n_test and n_train > 1:
                n_train -= 1
            elif n_val >= n_test and n_val > 1:
                n_val -= 1
            else:
                n_test -= 1

        cls_train = paths[:n_train]
        cls_val = paths[n_train:n_train + n_val]
        cls_test = paths[n_train + n_val:n_train + n_val + n_test]

        train_items.extend((p, label) for p in cls_train)
        val_items.extend((p, label) for p in cls_val)
        test_items.extend((p, label) for p in cls_test)

    random.Random(SEED).shuffle(train_items)
    random.Random(SEED).shuffle(val_items)
    random.Random(SEED).shuffle(test_items)
    return train_items, val_items, test_items


def decode_image(path, label):
    img = tf.io.read_file(path)
    img = tf.image.decode_image(img, channels=3, expand_animations=False)
    img = tf.image.resize(img, IMG_SIZE)
    img = tf.cast(img, tf.float32)
    return img, label


def augment_train_image(image, label):
    """Field-style augmentation in the data pipeline (not in the Keras graph)."""
    image = tf.image.random_flip_left_right(image)
    image = tf.image.random_flip_up_down(image)
    image = tf.image.random_brightness(image, max_delta=0.25)
    image = tf.image.random_contrast(image, 0.75, 1.25)
    image = tf.image.random_saturation(image, 0.75, 1.25)
    image = tf.image.random_hue(image, max_delta=0.06)
    image = tf.clip_by_value(image, 0.0, 255.0)
    return image, label


def make_dataset(items, class_to_idx, training=False):
    paths = [p for p, _ in items]
    labels = [class_to_idx[lbl] for _, lbl in items]
    ds = tf.data.Dataset.from_tensor_slices((paths, labels))
    ds = ds.map(decode_image, num_parallel_calls=tf.data.AUTOTUNE)
    if training:
        ds = ds.map(augment_train_image, num_parallel_calls=tf.data.AUTOTUNE)
        ds = ds.shuffle(min(len(items), 5000), seed=SEED, reshuffle_each_iteration=True)
    ds = ds.batch(BATCH_SIZE).prefetch(tf.data.AUTOTUNE)
    return ds


def compute_class_weights(train_items, class_to_idx):
    counts = defaultdict(int)
    for _, label in train_items:
        counts[label] += 1
    total = sum(counts.values())
    num_classes = len(class_to_idx)
    weights = {}
    for label, idx in class_to_idx.items():
        # Inverse frequency weighting
        weights[idx] = total / (num_classes * max(counts[label], 1))
    return weights


def evaluate_model(model, test_ds, class_names):
    y_true = []
    y_pred = []
    for images, labels in test_ds:
        probs = model.predict(images, verbose=0)
        preds = np.argmax(probs, axis=1)
        y_true.extend(labels.numpy().tolist())
        y_pred.extend(preds.tolist())

    y_true = np.array(y_true)
    y_pred = np.array(y_pred)
    accuracy = float(np.mean(y_true == y_pred)) if len(y_true) else 0.0

    cm = tf.math.confusion_matrix(y_true, y_pred, num_classes=len(class_names)).numpy().tolist()
    return {"test_accuracy": round(accuracy * 100, 2), "confusion_matrix": cm}


def main():
    tf.random.set_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)

    print("Collecting samples...")
    by_class = collect_samples()
    class_names = sorted(by_class.keys())
    class_to_idx = {c: i for i, c in enumerate(class_names)}

    print(f"Classes after cleanup: {len(class_names)}")
    print("Sample counts (first 12):", {k: len(by_class[k]) for k in class_names[:12]})

    train_items, val_items, test_items = split_per_class(by_class)
    print(f"Train: {len(train_items)}, Val: {len(val_items)}, Test: {len(test_items)}")

    train_ds = make_dataset(train_items, class_to_idx, training=True)
    val_ds = make_dataset(val_items, class_to_idx, training=False)
    test_ds = make_dataset(test_items, class_to_idx, training=False)

    model, base_model = build_plant_classifier(num_classes=len(class_names))
    class_weights = compute_class_weights(train_items, class_to_idx)

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    callbacks = [
        tf.keras.callbacks.ModelCheckpoint(
            filepath=str(WEIGHTS_PATH),
            monitor="val_accuracy",
            mode="max",
            save_best_only=True,
            save_weights_only=True,
        ),
        tf.keras.callbacks.EarlyStopping(
            monitor="val_accuracy",
            mode="max",
            patience=4,
            restore_best_weights=True,
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss",
            factor=0.3,
            patience=2,
            min_lr=1e-7,
        ),
    ]

    model.compile(
        optimizer=tf.keras.optimizers.Adam(1e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    print("Training classifier head...")
    model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=EPOCHS_HEAD,
        class_weight=class_weights,
        callbacks=callbacks,
        verbose=1,
    )

    print("Fine-tuning top EfficientNet layers...")
    base_model.trainable = True
    for layer in base_model.layers[:-40]:
        layer.trainable = False

    model.compile(
        optimizer=tf.keras.optimizers.Adam(1e-5),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=EPOCHS_FINE,
        class_weight=class_weights,
        callbacks=callbacks,
        verbose=1,
    )

    # Persist weights (Keras save_weights/load_weights hits "axes don't match" on this stack).
    np.save(
        str(WEIGHTS_FINAL),
        np.array(model.get_weights(), dtype=object),
        allow_pickle=True,
    )
    best_model, _ = build_plant_classifier(num_classes=len(class_names))
    best_model.set_weights(list(np.load(str(WEIGHTS_FINAL), allow_pickle=True)))

    with open(CLASSES_PATH, "w", encoding="utf-8") as f:
        json.dump(class_names, f, indent=2)

    report = evaluate_model(best_model, test_ds, class_names)
    report.update(
        {
            "num_classes": len(class_names),
            "class_names": class_names,
            "train_samples": len(train_items),
            "val_samples": len(val_items),
            "test_samples": len(test_items),
        }
    )

    with open(EVAL_PATH, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(f"Saved weights to: {WEIGHTS_FINAL}")
    print(f"Saved classes to: {CLASSES_PATH}")
    print(f"Saved eval report to: {EVAL_PATH}")
    print(f"Test accuracy: {report['test_accuracy']}%")


if __name__ == "__main__":
    main()
