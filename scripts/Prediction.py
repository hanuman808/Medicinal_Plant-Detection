import numpy as np
import tensorflow as tf
from tensorflow.keras.preprocessing.image import img_to_array, load_img
import json

# Load model (.keras)
model = tf.keras.models.load_model("model/model.keras")

# Load class names
with open("model/classes.json", "r") as f:
    class_names = json.load(f)

# Load image
image_path = "test.jpg"
image = load_img(image_path, target_size=(224, 224))

image_array = img_to_array(image) / 255.0
image_array = np.expand_dims(image_array, axis=0)

# Predict
predictions = model.predict(image_array)[0]

predicted_index = np.argmax(predictions)
confidence = predictions[predicted_index]

# Output
if confidence < 0.3:
    print("⚠️ Unknown plant (low confidence)")
else:
    print("🌿 Predicted Plant:", class_names[predicted_index])
    print("📊 Confidence:", round(confidence * 100, 2), "%")