import logging
from pathlib import Path

import tensorflow as tf


BASE_DIR = Path(__file__).resolve().parent
PRIMARY_MODEL = BASE_DIR / "tomato_model.tflite"
BACKUP_MODEL = BASE_DIR / "tomato_model_old.tflite"
logger = logging.getLogger(__name__)


def load_tflite_model():
    failures = []

    for model_path in (PRIMARY_MODEL, BACKUP_MODEL):
        try:
            interpreter = tf.lite.Interpreter(model_path=str(model_path))
            interpreter.allocate_tensors()
            return interpreter
        except (OSError, RuntimeError, ValueError) as error:
            failures.append((model_path, error))
            if model_path == PRIMARY_MODEL:
                logger.warning(
                    "Could not load primary model %s; trying backup %s: %s",
                    PRIMARY_MODEL,
                    BACKUP_MODEL,
                    error,
                )

    failure_details = "; ".join(
        f"{model_path}: {error}" for model_path, error in failures
    )
    raise RuntimeError(
        f"Could not load either TensorFlow Lite model: {failure_details}"
    ) from failures[-1][1]
