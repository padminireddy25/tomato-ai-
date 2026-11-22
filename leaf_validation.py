import numpy as np
from PIL import Image


def remove_transparency(img: Image.Image, bg_color=(240, 240, 240)) -> Image.Image:
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        alpha = img.convert("RGBA")
        bg = Image.new("RGBA", alpha.size, bg_color + (255,))
        return Image.alpha_composite(bg, alpha).convert("RGB")
    return img.convert("RGB")


def is_likely_leaf(img: Image.Image) -> bool:
    rgb = remove_transparency(img, bg_color=(255, 255, 255))
    hsv = np.array(rgb.resize((224, 224)).convert("HSV"))
    hue, saturation, value = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    green = (hue > 30) & (hue < 95) & (saturation > 50) & (value > 40)

    center = green[56:168, 56:168]
    return green.mean() >= 0.08 and center.mean() >= 0.20


def preprocess_leaf_image(img: Image.Image, target_size=(224, 224)) -> Image.Image:
    """Convert to RGB and resize like the model's training and inference pipeline."""
    rgb = remove_transparency(img, bg_color=(240, 240, 240))
    return rgb.resize(target_size, Image.Resampling.BILINEAR)
