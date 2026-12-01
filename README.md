# Tomato AI – Tomato Disease Detection

Tomato AI is a project I built to detect diseases in tomato plants using images of their leaves.

The idea behind this project is simple: instead of identifying plant diseases manually, users can upload a picture of a tomato leaf and let the application predict whether the plant is healthy or affected by a disease.

I built this project using Python, TensorFlow Lite, Streamlit and Flask.

## Features

- Upload a tomato leaf image for disease detection.
- Paste an image directly from the clipboard.
- Check whether the uploaded image contains a leaf.
- Detect different tomato leaf diseases.
- Display the predicted disease with a confidence score.
- Save previous predictions in a database.
- Access disease detection through a web interface or REST API.

## Diseases Supported

The model can identify the following 10 categories:

1. Bacterial Spot
2. Early Blight
3. Late Blight
4. Leaf Mold
5. Septoria Leaf Spot
6. Spider Mites
7. Target Spot
8. Tomato Yellow Leaf Curl Virus
9. Tomato Mosaic Virus
10. Healthy Leaf

## Technologies Used

- **Python** – Main programming language.
- **TensorFlow Lite** – Used to run the trained disease detection model.
- **Streamlit** – Used to build the application interface.
- **Flask** – Used to create the REST API.
- **SQLite** – Used to store prediction history.
- **NumPy** – Used for image data processing.
- **Pillow (PIL)** – Used for image handling.

## Project Structure

```text
tomato-ai-/
│
├── app.py
├── api.py
├── model_loader.py
├── leaf_validation.py
├── clipboard_image.py
│
├── tomato_model.tflite
├── tomato_model_old.tflite
│
├── crop_disease.db
├── edgeai.ipynb
│
├── run_api.bat
├── run_demo.bat
│
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/padminireddy25/tomato-ai-.git
```

### 2. Open the project folder

```bash
cd tomato-ai-
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the environment

For Windows:

```bash
venv\Scripts\activate
```

### 5. Install the required packages

```bash
pip install streamlit tensorflow numpy pillow flask flask-cors
```

### 6. Run the application

```bash
streamlit run app.py
```

The application should open in your browser.

## Running the API

The project also includes a Flask API.

To start it, run:

```bash
python api.py
```

The API runs on:

```text
http://localhost:5000
```

The `/predict` endpoint accepts an image and returns the predicted disease along with its confidence score.

## How It Works

1. Upload or paste an image of a tomato leaf.
2. The application checks the uploaded image.
3. The image is resized and prepared for the model.
4. The TensorFlow Lite model processes the image.
5. The predicted disease and confidence score are displayed.
6. The prediction is saved in the database.

## What's Next?

There are still many things I would like to improve in this project, such as adding more plant disease categories, improving prediction accuracy, and providing useful information about how to manage detected diseases.

## About

**Developed by D S PADMINI**

GitHub: [padminireddy25](https://github.com/padminireddy25)

This project was built as a learning experience to explore machine learning, image processing and application development.

---

*Thanks for checking out Tomato AI! 🍅*
