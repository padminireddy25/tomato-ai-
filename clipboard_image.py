import base64
from io import BytesIO

import streamlit as st
from PIL import Image


_clipboard_component = st.components.v2.component(
    "tomato_leaf_clipboard_image",
    html="""
        <div class="paste-area" tabindex="0" role="button"
             aria-label="Paste the image here">
            <span>Paste the image here</span>
            <span class="paste-status" aria-live="polite"></span>
        </div>
    """,
    css="""
        .paste-area {
            display: flex;
            flex-direction: column;
            gap: 0.4rem;
            padding: 1.25rem;
            border: 2px dashed #8a8a8a;
            border-radius: 0.75rem;
            cursor: text;
        }
        .paste-area:focus {
            outline: 2px solid #ff4b4b;
            outline-offset: 2px;
        }
        .paste-status {
            color: #555;
        }
    """,
    js="""
        export default function({ parentElement, setStateValue }) {
            const area = parentElement.querySelector(".paste-area");
            const status = parentElement.querySelector(".paste-status");

            area.addEventListener("paste", (event) => {
                const items = Array.from(event.clipboardData?.items ?? []);
                const imageItem = items.find((item) => item.type.startsWith("image/"));
                if (!imageItem) {
                    status.textContent = "No image found. Copy an image and try again.";
                    return;
                }

                event.preventDefault();
                const file = imageItem.getAsFile();
                if (!file) {
                    status.textContent = "The clipboard image could not be read.";
                    return;
                }

                const reader = new FileReader();
                reader.onerror = () => {
                    status.textContent = "The clipboard image could not be read.";
                };
                reader.onload = () => {
                    const image = new Image();
                    image.onerror = () => {
                        status.textContent = "The clipboard image could not be processed.";
                    };
                    image.onload = () => {
                        const scale = Math.min(1, 1024 / Math.max(image.width, image.height));
                        const canvas = document.createElement("canvas");
                        canvas.width = Math.round(image.width * scale);
                        canvas.height = Math.round(image.height * scale);
                        canvas.getContext("2d").drawImage(image, 0, 0, canvas.width, canvas.height);
                        setStateValue("image", canvas.toDataURL("image/jpeg", 0.85));
                    };
                    image.src = reader.result;
                };
                reader.readAsDataURL(file);
            });
        }
    """,
)


def pasted_image() -> Image.Image | None:
    result = _clipboard_component(
        key="tomato_leaf_clipboard",
        default={"image": None},
        on_image_change=lambda: None,
    )
    if not result.image:
        return None

    encoded_image = result.image.partition(",")[2]
    image_bytes = base64.b64decode(encoded_image, validate=True)
    with Image.open(BytesIO(image_bytes)) as image:
        return image.convert("RGB")
