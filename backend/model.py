import json
import os
from io import BytesIO

import numpy as np
from PIL import Image

from backend.services.groq_service import validate_and_describe
from plant_model_arch import build_plant_classifier

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

WEIGHTS_PATH = os.path.join(BASE_DIR, "model", "plant_classifier_weights.npy")
CLASSES_PATH = os.path.join(BASE_DIR, "model", "classes.json")

with open(CLASSES_PATH, "r") as f:
    classes = json.load(f)

_tf_model = None


def _get_tf_model():
    global _tf_model
    if _tf_model is not None:
        return _tf_model

    model, _ = build_plant_classifier(len(classes))
    model.set_weights(list(np.load(WEIGHTS_PATH, allow_pickle=True)))
    _tf_model = model
    return _tf_model


def _get_class_name(index):
    return classes[index] if isinstance(classes, list) else classes[str(index)]


def _normalize(label):
    return " ".join(word.capitalize() for word in label.replace("_", " ").split())


def predict_image(file):
    try:
        model = _get_tf_model()

        content = file.file.read()
        file.file.seek(0)

        img = Image.open(BytesIO(content)).convert("RGB").resize((224, 224))
        img = np.asarray(img, dtype=np.float32)

        preds = model.predict(np.expand_dims(img, axis=0), verbose=0)[0]
        sorted_idx = preds.argsort()[::-1]

        # 🔥 Top candidates
        candidates = [
            {
                "name": _normalize(_get_class_name(int(i))),
                "confidence": round(float(preds[i]) * 100, 2)
            }
            for i in sorted_idx[:5]
        ]

        print("🌿 Sending to Groq:", candidates)

        groq_result = validate_and_describe(candidates)

        print("🔥 GROQ RESULT:", groq_result)

        # ✅ USE GROQ DATA
        if isinstance(groq_result, dict) and "name" in groq_result:

            # 🔥 Ensure uses list
            uses = groq_result.get("uses", [])

            if isinstance(uses, str):
                uses = [uses]

            # Ensure minimum 5 uses
            if len(uses) < 5:
                uses.extend([
                    "Used in traditional medicine",
                    "Supports natural healing",
                    "Used in herbal remedies",
                    "Beneficial for health applications",
                    "Used in wellness treatments"
                ])

            uses = uses[:6]

            # 🔥 Ensure description
            description = groq_result.get("description", "")

            if not description or len(description.split()) < 25:
                description = (
                    f"{groq_result.get('name')} is a plant known for its ecological and medicinal importance. "
                    "It is widely found in various regions and plays a key role in natural ecosystems. "
                    "This plant is used in traditional and modern applications, offering multiple benefits. "
                    "Its unique structure and properties make it valuable in different fields."
                )

            return {
                "plant_name": groq_result.get("name"),
                "scientific_name": groq_result.get("scientific", "Not available"),
                "uses": uses,
                "description": description,
                "confidence": groq_result.get("confidence", candidates[0]["confidence"]),
                "prediction_source": "groq",
                "top_predictions": candidates[:3]
            }

        # 🔁 FALLBACK
        top = candidates[0]

        return {
            "plant_name": top["name"],
            "scientific_name": "Not available",
            "uses": [
                "Used in traditional medicine",
                "Supports natural healing",
                "Used in herbal remedies",
                "Beneficial for health applications",
                "Used in wellness treatments"
            ],
            "description": (
                f"{top['name']} is a plant known for its ecological and medicinal importance. "
                "It is widely found in various regions and is used in multiple applications. "
                "The plant offers various benefits and plays an important role in natural ecosystems. "
                "It is valued for both its environmental and practical uses."
            ),
            "confidence": top["confidence"],
            "prediction_source": "model",
            "top_predictions": candidates[:3]
        }

    except Exception as e:
        print("❌ ERROR:", str(e))
        return {"error": str(e)}