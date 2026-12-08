"""Entraînement et évaluation du classifieur d'images alimentaires basé sur MobileNetV2."""

from pathlib import Path

from matplotlib import pyplot as plt
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers

from dl.config import IMAGES_DIR, IMG_SIZE, MODELS_DIR, NUM_CLASSES, SEED
from dl.datasets_classifier import build_datasets
from dl.finetuning import create_training_callbacks, finetune_model


def build_model(num_classes: int) -> tuple[keras.Model, keras.Model]:
    """Construit le modèle de classification par transfert d'apprentissage.

    Charge MobileNetV2 pré-entraîné sur ImageNet (sans sa tête d'origine), gèle
    l'ensemble de ses poids pour la phase 1, puis ajoute les couches d'augmentation
    de données, de normalisation `[-1, 1]` et la tête de classification personnalisée.

    Args:
        num_classes: Nombre de classes cibles de la couche de sortie softmax.

    Returns:
        Tuple `(model, base_model)` contenant le modèle Keras complet et le
        backbone MobileNetV2 sous-jacent.
    """
    # 1. Chargement du backbone (extracteur de caractéristiques) pré-entraîné sur ImageNet
    base_model = keras.applications.MobileNetV2(
        input_shape=(*IMG_SIZE, 3),  # (224, 224, 3) : résolution native de MobileNetV2
        include_top=False,
        weights="imagenet",
    )

    # Phase 1 (Feature Extraction) : gèle tous les poids du backbone pour protéger
    # les filtres pré-entraînés des gradients élevés de la nouvelle tête Dense aléatoire
    base_model.trainable = False

    inputs = keras.Input(shape=(*IMG_SIZE, 3), name="input_image")

    # Augmentation de données active uniquement pendant l'entraînement (training=True)
    x = layers.RandomRotation(0.1)(inputs)
    x = layers.RandomZoom(0.1)(x)
    x = layers.RandomTranslation(0.1, 0.1)(x)

    # 2. Prétraitement intégré : convertit [0, 255] vers [-1, 1] attendu par MobileNetV2
    x = layers.Rescaling(scale=1.0 / 127.5, offset=-1.0, name="preprocess")(x)

    # 3. Passage dans le backbone avec training=False pour maintenir les couches
    # BatchNormalization en mode inférence (moyennes/variances ImageNet figées)
    x = base_model(x, training=False)

    # 4. Tête de classification personnalisée
    x = layers.GlobalAveragePooling2D(name="gap")(x)
    x = layers.Dropout(0.3, name="dropout")(x)  # Régularisation contre le surapprentissage
    outputs = layers.Dense(num_classes, activation="softmax", name="predictions")(x)

    model = keras.Model(inputs, outputs, name="mobilenetv2_transfer_classifier")
    return model, base_model


def transfer_learning(
    model: keras.Model,
    train_dataset: tf.data.Dataset,
    val_dataset: tf.data.Dataset,
    epochs: int = 20,
) -> keras.callbacks.History:
    """Entraîne uniquement la tête de classification avec le backbone gelé (phase 1).

    Compile le modèle avec Adam (`lr=1e-3`), lance l'entraînement avec arrêt
    précoce, réduction du taux d'apprentissage et sauvegarde du meilleur modèle
    dans `MODELS_DIR`.

    Args:
        model: Modèle Keras dont le backbone est gelé.
        train_dataset: Jeu de données d'entraînement.
        val_dataset: Jeu de données de validation.
        epochs: Nombre maximal d'époques d'entraînement.

    Returns:
        Objet `History` contenant les métriques par époque de la phase 1.
    """
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=1e-3),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )

    checkpoint_path = MODELS_DIR / "step1_transfer_learning.keras"
    training_callbacks = create_training_callbacks(
        checkpoint_path=checkpoint_path,
        min_lr=1e-5,
    )

    history = model.fit(
        train_dataset,
        validation_data=val_dataset,
        epochs=epochs,
        verbose=1,
        callbacks=training_callbacks,
    )

    _, val_acc = model.evaluate(val_dataset, verbose=0)
    print(f"\nTransfer learning completed - Val Accuracy: {val_acc:.4f} ({val_acc * 100:.2f}%)")
    return history


def plot_loss_acc(
    history: keras.callbacks.History,
    title: str = "",
    save_as: Path | str | None = None,
) -> None:
    """Trace et enregistre ou affiche les courbes de perte et de précision.

    Args:
        history: Historique d'entraînement retourné par `model.fit()`.
        title: Complément de titre affiché sur les graphiques.
        save_as: Chemin optionnel pour sauvegarder la figure. Si absent, affiche
            la figure à l'écran.
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 4))

    ax1.plot(history.history["loss"], label="Entraînement", linewidth=2)
    ax1.plot(history.history["val_loss"], label="Validation", linewidth=2, linestyle="--")
    ax1.set_title(f"Loss {title}".strip())
    ax1.set_xlabel("Époque")
    ax1.set_ylabel("Loss")
    ax1.legend()
    ax1.grid(alpha=0.3)

    ax2.plot(history.history["accuracy"], label="Entraînement", linewidth=2)
    ax2.plot(history.history["val_accuracy"], label="Validation", linewidth=2, linestyle="--")
    ax2.set_title(f"Accuracy {title}".strip())
    ax2.set_xlabel("Époque")
    ax2.set_ylabel("Accuracy")
    ax2.legend()
    ax2.grid(alpha=0.3)

    plt.tight_layout()
    if save_as:
        output_path = Path(save_as)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(output_path)
        plt.close(fig)
    else:
        plt.show()


def main() -> None:
    """Exécute le pipeline complet : données, transfer learning, fine-tuning et test."""
    # Fixe les graines aléatoires (Python, NumPy, TensorFlow/Keras) pour la reproductibilité
    keras.utils.set_random_seed(SEED)

    train_dataset, val_dataset, test_dataset = build_datasets(IMAGES_DIR)
    model, base_model = build_model(NUM_CLASSES)

    transfer_learning(model, train_dataset, val_dataset)
    finetune_history = finetune_model(model, base_model, train_dataset, val_dataset)

    test_loss, test_acc = model.evaluate(test_dataset, verbose=0)
    print(
        f"\nTest evaluation - Test Loss: {test_loss:.4f} - "
        f"Test Accuracy: {test_acc:.4f} ({test_acc * 100:.2f}%)"
    )

    plot_loss_acc(
        finetune_history,
        title="— MobileNetV2 (Fine-Tuning) - Avec augmentation de données",
        save_as=MODELS_DIR / "loss_and_accuracy_curve.png",
    )


if __name__ == "__main__":
    main()