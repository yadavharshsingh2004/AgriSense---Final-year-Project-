import os
import json
import numpy as np
import tensorflow as tf
from flask import Flask, request, jsonify
from flask_cors import CORS   # ✅ ADDED
from PIL import Image

# -----------------------------
# INIT
# -----------------------------
app = Flask(__name__)
CORS(app)   

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "../model/plant_model.h5")
CLASS_PATH = os.path.join(BASE_DIR, "../model/class_names.json")

print("🔄 Loading model...")
model = tf.keras.models.load_model(MODEL_PATH)

with open(CLASS_PATH) as f:
    class_names = json.load(f)

print("✅ Model Loaded")
print("Classes:", class_names)


DISEASE_METADATA = {
    "early": {
        "severity": "Moderate",
        "severity_level": 2,
        "description": "Early stage infection detected. Spread is limited but action is needed.",
        "treatments": [
            "Remove and destroy infected leaves immediately.",
            "Apply copper-based fungicide (e.g., Bordeaux mixture) every 7–10 days.",
            "Avoid overhead watering; water at the base of the plant.",
            "Ensure proper plant spacing for air circulation.",
            "Monitor closely for progression to late-stage blight."
        ],
        "urgency": "Act within 48 hours to prevent spread."
    },
    "late": {
        "severity": "Severe",
        "severity_level": 3,
        "description": "Late stage infection detected. Significant crop damage is likely.",
        "treatments": [
            "Immediately remove and bag all infected plant material — do not compost.",
            "Apply systemic fungicide (e.g., Mancozeb or Chlorothalonil) as soon as possible.",
            "Consider removing heavily infected plants entirely to protect nearby crops.",
            "Disinfect all tools with 10% bleach solution after use.",
            "Apply preventive fungicide to neighbouring healthy plants.",
            "Consult an agronomist if more than 30% of crop is affected."
        ],
        "urgency": "Immediate action required. Risk of total crop loss is high."
    },
    "healthy": {
        "severity": "None",
        "severity_level": 0,
        "description": "Plant appears healthy. No disease detected.",
        "treatments": [
            "Continue regular watering and fertilisation schedule.",
            "Maintain good field hygiene — remove dead leaves and debris.",
            "Apply preventive neem oil spray every 2 weeks during humid conditions.",
            "Rotate crops each season to reduce soil-borne disease risk.",
            "Monitor weekly for any early signs of stress or infection."
        ],
        "urgency": "No immediate action required. Maintain preventive care."
    }
}

SEVERITY_COLORS = {
    0: "green",
    1: "yellow",
    2: "orange",
    3: "red"
}

def get_disease_metadata(disease_name: str) -> dict:
    key = disease_name.lower().strip()

    if key in DISEASE_METADATA:
        return DISEASE_METADATA[key]

    for disease_key in DISEASE_METADATA:
        if disease_key in key or key in disease_key:
            return DISEASE_METADATA[disease_key]

    return {
        "severity": "Unknown",
        "severity_level": 1,
        "description": "Disease identified but no metadata available.",
        "treatments": [
            "Isolate affected plants immediately.",
            "Consult a local agronomist or plant pathologist for identification.",
            "Document symptoms with photos for expert review.",
            "Avoid spreading soil or plant material to unaffected areas."
        ],
        "urgency": "Seek expert advice promptly."
    }

# -----------------------------
# HOME ROUTE
# -----------------------------
@app.route("/")
def home():
    return "AgriSense Backend Running 🚀"

# -----------------------------
# IMAGE PREPROCESS
# -----------------------------
def preprocess_image(image):
    image = image.resize((224, 224))
    image = np.array(image) / 255.0
    image = np.expand_dims(image, axis=0)
    return image

# -----------------------------
# PREDICT API
# -----------------------------
@app.route("/predict", methods=["POST"])
def predict():
    try:
        file = request.files.get("image")
        
        if file is None or file.filename == "":
            return jsonify({"error": "No image uploaded"})
            
        image = Image.open(file).convert("RGB")
        processed = preprocess_image(image)

        preds = model.predict(processed)
        index = np.argmax(preds)
        confidence = float(np.max(preds) * 100)
        disease_name = class_names[index]

        meta = get_disease_metadata(disease_name)

        result = {
            "disease": disease_name,
            "confidence": round(confidence, 2),
            "severity": meta["severity"],
            "severity_level": meta["severity_level"],
            "severity_color": SEVERITY_COLORS.get(meta["severity_level"], "grey"),
            "description": meta["description"],
            "urgency": meta["urgency"],
            "treatments": meta["treatments"]
        }

        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)})

# -----------------------------
# RUN SERVER
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)