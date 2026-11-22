from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
from PIL import Image, UnidentifiedImageError
import sqlite3
from datetime import datetime
import io
from pathlib import Path
from leaf_validation import is_likely_leaf, preprocess_leaf_image
from model_loader import load_tflite_model

app = Flask(__name__)
CORS(app)

BASE_DIR = Path(__file__).resolve().parent

interpreter = load_tflite_model()
input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

class_names = [
    'Tomato___Bacterial_spot',
    'Tomato___Early_blight',
    'Tomato___Late_blight',
    'Tomato___Leaf_Mold',
    'Tomato___Septoria_leaf_spot',
    'Tomato___Spider_mites Two-spotted_spider_mite',
    'Tomato___Target_Spot',
    'Tomato___Tomato_Yellow_Leaf_Curl_Virus',
    'Tomato___Tomato_mosaic_virus',
    'Tomato___healthy'
]


def predict(img):
    processed = preprocess_leaf_image(img)
    img_array = np.array(processed, dtype=np.float32) / 255.0
    img_array = np.expand_dims(img_array, axis=0)
    interpreter.set_tensor(input_details[0]['index'], img_array)
    interpreter.invoke()
    output = interpreter.get_tensor(output_details[0]['index'])[0]
    predicted_idx = np.argmax(output)
    confidence = float(output[predicted_idx])
    return class_names[predicted_idx], confidence


def log_prediction(filename, predicted_class, confidence):
    conn = sqlite3.connect(BASE_DIR / "crop_disease.db")
    cursor = conn.cursor()
    cursor.execute(
        "CREATE TABLE IF NOT EXISTS predictions "
        "(id INTEGER PRIMARY KEY AUTOINCREMENT, image_name TEXT, predicted_class TEXT, confidence REAL, timestamp TEXT)"
    )
    cursor.execute(
        "INSERT INTO predictions (image_name, predicted_class, confidence, timestamp) VALUES (?, ?, ?, ?)",
        (filename, predicted_class, confidence, datetime.now().isoformat())
    )
    conn.commit()
    conn.close()


@app.route("/")
def home():
    return "Crop disease API is running"


@app.route("/predict", methods=["POST"])
def predict_route():
    file = request.files.get("image")
    if file is None or not file.filename:
        return jsonify({"error": "Please upload an image using the 'image' field."}), 400

    try:
        img = Image.open(io.BytesIO(file.read()))
    except (UnidentifiedImageError, OSError):
        return jsonify({"error": "The uploaded file is not a valid image."}), 400

    if not is_likely_leaf(img):
        return jsonify({"error": "Please upload an image of a tomato leaf."}), 400

    label, conf = predict(img)
    log_prediction(file.filename, label, conf)
    
    display_name = label.replace("Tomato___", "").replace("_", " ")
    if display_name.lower() == "healthy":
        display_name = "Healthy"

    return jsonify({
        "disease": display_name,
        "confidence": round(conf * 100, 1)
    })


if __name__ == "__main__":
    app.run(port=5000)
