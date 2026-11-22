import streamlit as st
import numpy as np
from PIL import Image
import sqlite3
from datetime import datetime
from leaf_validation import is_likely_leaf, preprocess_leaf_image
from clipboard_image import pasted_image
from model_loader import load_tflite_model

st.title("Tomato Leaf Disease Detector")
st.write("Upload or paste a tomato leaf photo to detect disease")


@st.cache_resource
def load_model():
    return load_tflite_model()


interpreter = load_model()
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
    conn = sqlite3.connect("crop_disease.db")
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


input_method = st.radio("Choose how to provide an image", ["Upload image", "Paste from clipboard"], horizontal=True)
img = None
image_name = None

if input_method == "Upload image":
    uploaded_file = st.file_uploader("Choose a leaf image", type=["jpg", "jpeg", "png"])
    if uploaded_file is not None:
        img = Image.open(uploaded_file)
        image_name = uploaded_file.name
else:
    img = pasted_image()
    if img is not None:
        image_name = "pasted_image.jpg"

if img is not None:
    st.image(img, caption="Uploaded image", width=300)
    if st.button("Detect Disease"):
        if not is_likely_leaf(img):
            st.warning("Please upload an image of a tomato leaf.")
        else:
            label, conf = predict(img)
            log_prediction(image_name, label, conf)
            display_name = label.replace("Tomato___", "").replace("_", " ")
            if display_name.lower() == "healthy":
                display_name = "Healthy"
            st.success("Prediction: " + display_name)
            st.write("Confidence: " + str(round(conf * 100, 1)) + "%")

st.divider()
st.subheader("Recent Predictions")

conn = sqlite3.connect("crop_disease.db")
cursor = conn.cursor()
cursor.execute(
    "CREATE TABLE IF NOT EXISTS predictions "
    "(id INTEGER PRIMARY KEY AUTOINCREMENT, image_name TEXT, predicted_class TEXT, confidence REAL, timestamp TEXT)"
)
cursor.execute("SELECT image_name, predicted_class, confidence, timestamp FROM predictions ORDER BY id DESC LIMIT 5")
rows = cursor.fetchall()
conn.close()

for row in rows:
    raw_class = row[1].replace("Tomato___", "").replace("_", " ")
    if raw_class.lower() == "healthy":
        raw_class = "Healthy"
    st.write(row[0] + " -> " + raw_class + " (" + str(round(row[2] * 100, 1)) + "%) - " + row[3][:19])
