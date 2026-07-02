"""
Shared EfficientNet-B0 plant classifier (training + backend inference).

Augmentation is done in the tf.data pipeline (retrain_model), not inside this graph,
so weights save/load stays reliable with EfficientNet on Keras 3.
"""

import tensorflow as tf
from tensorflow.keras import layers

IMG_SIZE = (224, 224)


def build_plant_classifier(num_classes: int):
    """Returns (full_model, base_model). Input: float32 RGB 0–255, shape (224,224,3)."""
    base_model = tf.keras.applications.EfficientNetB0(
        include_top=False,
        weights="imagenet",
        input_shape=(IMG_SIZE[0], IMG_SIZE[1], 3),
    )
    base_model.trainable = False

    inputs = tf.keras.Input(shape=(IMG_SIZE[0], IMG_SIZE[1], 3))
    x = tf.keras.applications.efficientnet.preprocess_input(inputs)
    x = base_model(x, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dropout(0.3)(x)
    x = layers.Dense(256, activation="relu")(x)
    x = layers.Dropout(0.25)(x)
    outputs = layers.Dense(num_classes, activation="softmax")(x)
    model = tf.keras.Model(inputs, outputs)
    return model, base_model
