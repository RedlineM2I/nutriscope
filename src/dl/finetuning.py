"""Fonctions de dégel sélectif et d'affinage (fine-tuning) du modèle MobileNetV2."""

from pathlib import Path

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import callbacks, layers

from dl.config import MODELS_DIR


def unfreeze_backbone_layers(base_model: keras.Model, nb_unfreeze: int = 30) -> None:
    """Dégèle les dernières couches du backbone tout en conservant les BatchNorm figées.

    Modifie les attributs `trainable` des couches du backbone en place. Cet appel
    doit impérativement précéder `model.compile()` pour que Keras prenne en compte
    les nouveaux poids entraînables.

    Args:
        base_model: Modèle backbone pré-entraîné intégré au classifieur.
        nb_unfreeze: Nombre de couches finales du backbone à dégeler.

    Raises:
        ValueError: Si `nb_unfreeze` est inférieur ou égal à zéro.
    """
    if nb_unfreeze <= 0:
        raise ValueError(f"nb_unfreeze must be strictly positive, got {nb_unfreeze}")

    # Active l'entraînement du backbone puis re-gèle tout sauf les nb_unfreeze dernières couches
    base_model.trainable = True
    for layer in base_model.layers[:-nb_unfreeze]:
        layer.trainable = False

    # Bonne pratique en fine-tuning : garder les couches BatchNormalization gelées
    # même dans la zone dégelée afin de ne pas déstabiliser les statistiques ImageNet
    for layer in base_model.layers[-nb_unfreeze:]:
        if isinstance(layer, layers.BatchNormalization):
            layer.trainable = False


def create_training_callbacks(
    checkpoint_path: Path,
    min_lr: float,
) -> list[callbacks.Callback]:
    """Construit la liste standard des callbacks d'entraînement et de sauvegarde.

    Crée automatiquement le répertoire parent du checkpoint si nécessaire.

    Args:
        checkpoint_path: Chemin du fichier `.keras` pour sauvegarder le meilleur modèle.
        min_lr: Borne inférieure du taux d'apprentissage pour `ReduceLROnPlateau`.

    Returns:
        Liste configurée contenant `EarlyStopping`, `ReduceLROnPlateau` et
        `ModelCheckpoint`.
    """
    checkpoint_path.parent.mkdir(parents=True, exist_ok=True)

    # Arrêt précoce sur val_loss pour limiter le surapprentissage
    early_stop = callbacks.EarlyStopping(
        monitor="val_loss",
        patience=4,
        start_from_epoch=0,
        restore_best_weights=True,
        verbose=1,
    )

    # Réduit le taux d'apprentissage si val_loss stagne
    reduce_lr = callbacks.ReduceLROnPlateau(
        monitor="val_loss",
        factor=0.5,
        patience=2,
        min_lr=min_lr,
        verbose=1,
    )

    # Sauvegarde alignée sur val_loss (même métrique qu'EarlyStopping)
    checkpoint = callbacks.ModelCheckpoint(
        filepath=str(checkpoint_path),
        monitor="val_loss",
        save_best_only=True,
        verbose=0,
    )

    return [early_stop, reduce_lr, checkpoint]


def finetune_model(
    model: keras.Model,
    base_model: keras.Model,
    train_dataset: tf.data.Dataset,
    val_dataset: tf.data.Dataset,
    nb_unfreeze: int = 30,
    epochs: int = 20,
) -> keras.callbacks.History:
    """Dégèle partiellement le backbone, recompile le modèle et lance le fine-tuning.

    Utilise un taux d'apprentissage très faible (`1e-5`, soit 100 fois plus petit
    qu'en phase 1) pour ajuster les dernières couches du backbone et la tête de
    classification sans dégrader les représentations pré-entraînées.

    Args:
        model: Modèle Keras complet issu de la phase 1 (transfer learning).
        base_model: Backbone pré-entraîné encapsulé dans `model`.
        train_dataset: Jeu de données d'entraînement.
        val_dataset: Jeu de données de validation.
        nb_unfreeze: Nombre de couches finales du backbone à dégeler.
        epochs: Nombre maximal d'époques d'entraînement.

    Returns:
        Objet `History` contenant l'évolution des métriques d'entraînement et de
        validation.
    """
    unfreeze_backbone_layers(base_model, nb_unfreeze=nb_unfreeze)

    # La recompilation est indispensable après la modification de layer.trainable
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=1e-5),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )

    checkpoint_path = MODELS_DIR / "step2_finetuning.keras"
    training_callbacks = create_training_callbacks(
        checkpoint_path=checkpoint_path,
        min_lr=1e-7,
    )

    history = model.fit(
        train_dataset,
        validation_data=val_dataset,
        epochs=epochs,
        verbose=1,
        callbacks=training_callbacks,
    )

    _, val_acc = model.evaluate(val_dataset, verbose=0)
    print(f"\nFine-tuning completed - Val Accuracy: {val_acc:.4f} ({val_acc * 100:.2f}%)")
    return history