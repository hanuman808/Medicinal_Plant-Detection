import matplotlib.pyplot as plt
import tensorflow as tf
from tensorflow.keras import Sequential
from tensorflow.keras.applications import Xception
from tensorflow.keras.layers import Dense, Dropout, Rescaling
import json

# =========================
# 1. LOAD DATASET
# =========================
dataset = image_dataset_from_directory(
    "dataset",
    shuffle=True,
    batch_size=32,
    image_size=(224, 224)
)

class_names = dataset.class_names
num_classes = len(class_names)

print("Classes:", class_names)
print("Number of classes:", num_classes)

# =========================
# 2. SPLIT DATASET
# =========================
def split_dataset(ds, train_split=0.75, val_split=0.15):
    ds_size = len(ds)
    train_size = int(train_split * ds_size)
    val_size = int(val_split * ds_size)

    train_ds = ds.take(train_size)
    val_ds = ds.skip(train_size).take(val_size)
    test_ds = ds.skip(train_size + val_size)

    return train_ds, val_ds, test_ds


train_data, val_data, test_data = split_dataset(dataset)

# =========================
# 3. OPTIMIZATION
# =========================
AUTOTUNE = tf.data.AUTOTUNE
train_data = train_data.prefetch(AUTOTUNE)
val_data = val_data.prefetch(AUTOTUNE)
test_data = test_data.prefetch(AUTOTUNE)

# =========================
# 4. DATA AUGMENTATION (🔥 FIX)
# =========================
data_augmentation = Sequential([
    tf.keras.layers.RandomFlip("horizontal"),
    tf.keras.layers.RandomRotation(0.2),
    tf.keras.layers.RandomZoom(0.2),
])

# =========================
# 5. PREPROCESSING
# =========================
resize_and_rescale = Sequential([
    Rescaling(1./255)
])

# =========================
# 6. LOAD BASE MODEL
# =========================
base_model = Xception(
    weights='imagenet',
    input_shape=(224, 224, 3),
    include_top=False,
    pooling='avg'
)

base_model.trainable = False

# =========================
# 7. BUILD MODEL
# =========================
inputs = tf.keras.Input(shape=(224, 224, 3))

x = data_augmentation(inputs)      # 🔥 FIX
x = resize_and_rescale(x)

x = base_model(x, training=False)
x = Dense(128, activation='relu')(x)
x = Dropout(0.3)(x)

outputs = Dense(num_classes, activation='softmax')(x)

model = tf.keras.Model(inputs, outputs)

# =========================
# 8. COMPILE
# =========================
model.compile(
    optimizer='adam',
    loss='sparse_categorical_crossentropy',
    metrics=['accuracy']
)

model.summary()

# =========================
# 9. TRAIN (PHASE 1)
# =========================
history = model.fit(
    train_data,
    validation_data=val_data,
    epochs=10
)

# =========================
# 🔥 10. FINE-TUNING (MAIN FIX)
# =========================
base_model.trainable = True

for layer in base_model.layers[:-20]:
    layer.trainable = False

model.compile(
    optimizer=tf.keras.optimizers.Adam(1e-5),
    loss='sparse_categorical_crossentropy',
    metrics=['accuracy']
)

print("\n🔁 Fine-tuning...\n")

history_fine = model.fit(
    train_data,
    validation_data=val_data,
    epochs=5
)

# =========================
# 11. EVALUATE
# =========================
model.evaluate(test_data)

# =========================
# 12. SAVE MODEL
# =========================
model.save("model/model.keras")
# =========================
# 13. SAVE CLASS NAMES
# =========================
with open("model/classes.json", "w") as f:
    json.dump(class_names, f)

# =========================
# 14. PLOT
# =========================
plt.plot(history.history['accuracy'] + history_fine.history['accuracy'])
plt.plot(history.history['val_accuracy'] + history_fine.history['val_accuracy'])

plt.title('Model Accuracy')
plt.ylabel('Accuracy')
plt.xlabel('Epoch')
plt.legend(['Train', 'Validation'], loc='upper left')
plt.show()