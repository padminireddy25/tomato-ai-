const imageInput = document.getElementById("imageInput");

const uploadArea = document.getElementById("uploadArea");

const previewContainer =
    document.getElementById("previewContainer");

const previewImage =
    document.getElementById("previewImage");

const detectButton =
    document.getElementById("detectButton");

const resultContent =
    document.getElementById("resultContent");

const statusBadge =
    document.getElementById("statusBadge");

const pasteStatus =
    document.getElementById("pasteStatus");

const pasteTargets = document.querySelectorAll(".paste-target");

const API_URL = "http://127.0.0.1:5000/predict";
let predictionRequestId = 0;


// ================= IMAGE UPLOAD =================

imageInput.addEventListener("change", function () {

    const file = this.files[0];

    if (!file) {
        return;
    }

    showImage(file);

});


function showImage(file) {

    if (!file.type.startsWith("image/")) {

        predictionRequestId += 1;
        imageInput.value = "";
        previewImage.src = "";
        previewContainer.style.display = "none";
        uploadArea.style.display = "flex";
        detectButton.disabled = true;
        statusBadge.textContent = "Failed";
        showError("Please upload a valid image file.");

        return;
    }

    const requestId = ++predictionRequestId;
    detectButton.disabled = true;
    statusBadge.textContent = "Loading image";

    const reader = new FileReader();


    reader.onload = function (event) {
        if (requestId !== predictionRequestId) {
            return;
        }

        previewImage.src = event.target.result;

        uploadArea.style.display = "none";

        previewContainer.style.display = "block";

        detectButton.disabled = false;
        detectButton.textContent = "🔬 Detect Disease";

        statusBadge.textContent = "Image Ready";

    };

    reader.onerror = function () {
        if (requestId !== predictionRequestId) {
            return;
        }

        imageInput.value = "";
        previewImage.src = "";
        previewContainer.style.display = "none";
        uploadArea.style.display = "flex";
        detectButton.disabled = true;
        statusBadge.textContent = "Failed";
        showError("The selected image could not be read. Please try another file.");
    };

    reader.readAsDataURL(file);
}


// ================= REMOVE IMAGE =================

function removeImage() {

    predictionRequestId += 1;
    imageInput.value = "";
    pasteStatus.textContent = "";

    previewImage.src = "";

    uploadArea.style.display = "flex";

    previewContainer.style.display = "none";

    detectButton.disabled = true;
    detectButton.textContent = "🔬 Detect Disease";

    statusBadge.textContent = "Waiting";


    resultContent.innerHTML = `

        <div class="result-placeholder">

            <div>🌱</div>

            <h3>No Detection Yet</h3>

            <p>
                Upload a tomato leaf image and
                click "Detect Disease".
            </p>

        </div>

    `;
}


function setSelectedImage(file) {
    const transfer = new DataTransfer();
    transfer.items.add(file);
    imageInput.files = transfer.files;
    showImage(file);
}


pasteTargets.forEach(target => {
    target.addEventListener("paste", function (event) {
        event.preventDefault();

        const imageItem = Array.from(event.clipboardData?.items || [])
            .find(item => item.kind === "file" && item.type.startsWith("image/"));
        const file = imageItem?.getAsFile();

        if (file) {
            setSelectedImage(file);
            pasteStatus.textContent = "Image pasted from clipboard.";
        }
    });
});


// ================= DETECT DISEASE =================

async function detectDisease(event) {
    if (event && typeof event.preventDefault === "function") {
        event.preventDefault();
    }

    const file = imageInput.files[0];
    if (!file) {
        statusBadge.textContent = "Waiting";
        showError("Please upload a tomato leaf image before detecting.");
        return;
    }

    const requestId = ++predictionRequestId;
    const formData = new FormData();
    formData.append("image", file);

    uploadArea.style.display = "none";
    previewContainer.style.display = "block";

    detectButton.disabled = true;

    detectButton.textContent = "🔄 Analyzing...";

    statusBadge.textContent = "Analyzing";


    resultContent.innerHTML = `

        <div class="result-placeholder">

            <div>🤖</div>

            <h3>Analyzing Image...</h3>

            <p>
                Our AI model is analyzing the
                tomato leaf.
            </p>

        </div>

    `;


    try {
        const response = await fetch(API_URL, {
            method: "POST",
            body: formData
        });
        let result;

        try {
            result = await response.json();
        } catch {
            throw new Error("The AI API returned an unreadable response. Check that api.py is running correctly.");
        }

        if (!response.ok) {
            throw new Error(result.error || "The image could not be analyzed.");
        }

        if (typeof result.disease !== "string"
            || typeof result.confidence !== "number"
            || !Number.isFinite(result.confidence)) {
            throw new Error("The AI API response is missing the disease or confidence result.");
        }

        if (requestId !== predictionRequestId) {
            return;
        }

        showPrediction(result.disease, result.confidence);
        statusBadge.textContent = "Completed";
    } catch (error) {
        if (requestId !== predictionRequestId) {
            return;
        }

        showError(error instanceof TypeError
            ? "Could not connect to the AI API. Check that api.py started successfully, review its terminal for model-loading errors, and confirm it is listening on port 5000."
            : error.message);
        statusBadge.textContent = "Failed";
    } finally {
        if (requestId === predictionRequestId) {
            detectButton.disabled = false;
            detectButton.textContent = "🔬 Detect Again";
        }
    }
}


// ================= SHOW RESULT =================

function showPrediction(disease, confidence) {
    const prediction = document.createElement("div");
    prediction.className = "prediction";

    const icon = document.createElement("div");
    icon.className = "prediction-icon";
    icon.textContent = disease.toLowerCase() === "healthy" ? "🍀" : "🍂";

    const heading = document.createElement("h2");
    heading.textContent = disease;

    const confidenceContainer = document.createElement("div");
    confidenceContainer.className = "confidence";

    const confidenceTop = document.createElement("div");
    confidenceTop.className = "confidence-top";

    const confidenceLabel = document.createElement("span");
    confidenceLabel.textContent = "Confidence";

    const confidenceValue = document.createElement("span");
    confidenceValue.textContent = `${confidence}%`;

    const confidenceBar = document.createElement("div");
    confidenceBar.className = "confidence-bar";

    const confidenceFill = document.createElement("div");
    confidenceFill.className = "confidence-fill";
    confidenceFill.style.width = `${Math.max(0, Math.min(100, Number(confidence) || 0))}%`;

    confidenceTop.append(confidenceLabel, confidenceValue);
    confidenceBar.append(confidenceFill);
    confidenceContainer.append(confidenceTop, confidenceBar);
    prediction.append(icon, heading, confidenceContainer);

    resultContent.replaceChildren(prediction);
}


function showError(message) {
    const placeholder = document.createElement("div");
    placeholder.className = "result-placeholder result-error";

    const icon = document.createElement("div");
    icon.textContent = "⚠️";

    const heading = document.createElement("h3");
    heading.textContent = "Analysis Failed";

    const description = document.createElement("p");
    description.textContent = message;

    placeholder.append(icon, heading, description);
    resultContent.replaceChildren(placeholder);
}


// ================= DRAG & DROP =================

uploadArea.addEventListener("dragover", function (event) {

    event.preventDefault();

    uploadArea.style.borderColor = "#1d8c46";

});


uploadArea.addEventListener("dragleave", function () {

    uploadArea.style.borderColor = "#b8d6c0";

});


uploadArea.addEventListener("drop", function (event) {

    event.preventDefault();

    uploadArea.style.borderColor = "#b8d6c0";


    const file = event.dataTransfer.files[0];


    if (!file) {
        return;
    }


    setSelectedImage(file);

});