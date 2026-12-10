from pathlib import Path

import tensorflow as tf
from tensorflow import keras

from dl.config import IMG_SIZE, MODELS_DIR, DL_DIR


def load_image(path: Path) -> tuple[tf.Tensor, tf.Tensor]:
    raw_bytes = tf.io.read_file(str(path))
    # decode_image gère aussi d'éventuels fichiers PNG/WebP renommés en .jpg
    image = tf.io.decode_image(raw_bytes, channels=3, expand_animations=False)
    image = tf.image.resize(image, IMG_SIZE)  # Valeurs float32 dans [0, 255]
    image.set_shape((*IMG_SIZE, 3))  # Figer la forme statique requise par Keras
    return image

def call_cnn(img_path) :

    img = load_image(path=img_path)
    model = keras.models.load_model(MODELS_DIR / "step2_finetuning.keras")
    print("Model loaded")
    print(model.predict(img))

if __name__ == '__main__':
    call_cnn(DL_DIR / "0039047001442.jpg")