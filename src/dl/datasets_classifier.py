"""Préparation des jeux de données TensorFlow pour la classification d'images alimentaires."""

from collections.abc import Sequence
from pathlib import Path

import pandas as pd
from PIL import Image
from sklearn.model_selection import train_test_split
import tensorflow as tf

from dl.config import BATCH_SIZE, FOOD_GROUPS, IMAGES_DIR, IMG_SIZE, SEED


def build_path_dataframe(images_dir: Path) -> pd.DataFrame:
    """Inventorie et vérifie les images JPEG présentes dans un dossier classé par groupe.

    Parcourt les sous-dossiers de `images_dir` selon la structure
    `<groupe_alimentaire>/<code>.jpg`, vérifie l'intégrité de l'en-tête avec
    Pillow et extrait les dimensions de chaque image.

    Args:
        images_dir: Répertoire racine contenant un sous-dossier par classe.

    Returns:
        DataFrame contenant les colonnes `path`, `food_group`, `code`, `width`,
        `height` et `ok`.
    """
    rows: list[dict[str, object]] = []
    for path in sorted(images_dir.glob("*/*.jpg")):
        try:
            # verify() lit l'en-tête sans décoder les pixels : rapide, détecte les fichiers corrompus
            with Image.open(path) as img:
                img.verify()
            with Image.open(path) as img:  # Il faut rouvrir l'image après verify()
                width, height = img.size
            is_valid = True
        except Exception:
            width = height = None
            is_valid = False
        rows.append(
            {
                "path": path,
                "food_group": path.parent.name,  # Le dossier parent correspond à l'étiquette
                "code": path.stem,  # Code-barres, conserve les zéros initiaux
                "width": width,
                "height": height,
                "ok": is_valid,
            }
        )
    return pd.DataFrame(rows)


def make_dataset(
    paths: pd.Series,
    labels: pd.Series,
    shuffle: bool,
    food_groups: Sequence[str] = FOOD_GROUPS,
) -> tf.data.Dataset:
    """Construit un `tf.data.Dataset` prêt pour l'entraînement ou l'évaluation.

    Encode les étiquettes textuelles en vecteurs one-hot selon l'ordre défini par
    `food_groups`, charge et redimensionne les images en parallèle, puis regroupe
    les exemples par lots avec préchargement.

    Args:
        paths: Série pandas contenant les chemins des fichiers image.
        labels: Série pandas contenant les étiquettes textuelles associées.
        shuffle: Indique s'il faut mélanger les exemples à chaque époque.
        food_groups: Séquence ordonnée des noms de classes attendus.

    Returns:
        Jeu de données TensorFlow contenant des paires `(image, one_hot_label)`.

    Raises:
        ValueError: Si des étiquettes présentes dans `labels` sont absentes de
            `food_groups`.
    """
    autotune = tf.data.AUTOTUNE
    class_to_idx = {group: idx for idx, group in enumerate(food_groups)}

    # Vérifie qu'aucune étiquette inconnue ne produise de NaN silencieux lors du mapping
    mapped_labels = labels.map(class_to_idx)
    if mapped_labels.isna().any():
        unknown = sorted(set(labels[mapped_labels.isna()].astype(str)))
        raise ValueError(f"Unknown food groups encountered in labels: {unknown}")

    # Convertit les chemins Path en str et les étiquettes en indices entiers
    path_list = paths.astype(str).tolist()
    label_ids = mapped_labels.astype("int32").to_numpy()

    # Crée un Dataset TensorFlow à partir des paires (chemin, id_classe)
    dataset = tf.data.Dataset.from_tensor_slices((path_list, label_ids))
    if shuffle:
        # Mélange uniquement l'entraînement pour éviter d'apprendre l'ordre des dossiers
        dataset = dataset.shuffle(len(path_list), seed=SEED)

    def load_image(path: tf.Tensor, label: tf.Tensor) -> tuple[tf.Tensor, tf.Tensor]:
        raw_bytes = tf.io.read_file(path)
        # decode_image gère aussi d'éventuels fichiers PNG/WebP renommés en .jpg
        image = tf.io.decode_image(raw_bytes, channels=3, expand_animations=False)
        image = tf.image.resize(image, IMG_SIZE)  # Valeurs float32 dans [0, 255]
        image.set_shape((*IMG_SIZE, 3))  # Figer la forme statique requise par Keras
        return image, tf.one_hot(label, len(food_groups))

    # Parallélise le chargement, regroupe par lots de BATCH_SIZE et précharge le lot suivant
    return (
        dataset.map(load_image, num_parallel_calls=autotune)
        .batch(BATCH_SIZE)
        .prefetch(autotune)
    )


def train_test_val_split(
    features: pd.DataFrame,
    labels: pd.Series,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.Series, pd.Series, pd.Series]:
    """Découpe les données de manière stratifiée en ensembles train, validation et test.

    Effectue un premier découpage 80 % / 20 % (train+val / test), puis un second
    découpage 90 % / 10 % sur la partie train+val, produisant une répartition
    finale de 72 % / 8 % / 20 %.

    Args:
        features: DataFrame des métadonnées d'images (hors étiquette cible).
        labels: Série pandas des étiquettes de classes utilisées pour la stratification.

    Returns:
        Tuple `(X_train, X_val, X_test, y_train, y_val, y_test)`.
    """
    x_train_raw, x_test, y_train_raw, y_test = train_test_split(
        features, labels, test_size=0.2, random_state=SEED, stratify=labels
    )
    x_train, x_val, y_train, y_val = train_test_split(
        x_train_raw, y_train_raw, test_size=0.1, random_state=SEED, stratify=y_train_raw
    )
    return x_train, x_val, x_test, y_train, y_val, y_test


def build_datasets(
    images_dir: Path = IMAGES_DIR,
    food_groups: Sequence[str] = FOOD_GROUPS,
) -> tuple[tf.data.Dataset, tf.data.Dataset, tf.data.Dataset]:
    """Construit les jeux de données d'entraînement, de validation et de test.

    Lit et filtre les images valides depuis `images_dir`, valide la présence de
    toutes les classes attendues dans `food_groups`, réalise un découpage stratifié
    et retourne les trois `tf.data.Dataset` correspondants.

    Args:
        images_dir: Répertoire racine des images classées par sous-dossier.
        food_groups: Séquence ordonnée des classes à inclure dans l'entraînement.

    Returns:
        Tuple `(train_dataset, val_dataset, test_dataset)`.

    Raises:
        ValueError: Si aucune image valide n'est trouvée ou si au moins une classe
            de `food_groups` est absente sur disque.
    """
    path_df = build_path_dataframe(images_dir)
    if path_df.empty:
        raise ValueError(f"No images found in {images_dir}")

    # Conserve uniquement les images valides appartenant aux classes configurées
    path_df = path_df[path_df["ok"] & path_df["food_group"].isin(food_groups)].copy()
    if path_df.empty:
        raise ValueError(f"No valid images found for configured food groups in {images_dir}")

    present_groups = set(path_df["food_group"].unique())
    missing_groups = sorted(set(food_groups) - present_groups)
    if missing_groups:
        raise ValueError(f"Missing image folders or valid images for groups: {missing_groups}")

    raw_labels = path_df["food_group"]
    raw_features = path_df.drop(columns=["food_group"])

    # Split stratifié : 72 % entraînement, 8 % validation, 20 % test
    x_train, x_val, x_test, y_train, y_val, y_test = train_test_val_split(
        raw_features, raw_labels
    )

    train_dataset = make_dataset(x_train["path"], y_train, shuffle=True, food_groups=food_groups)
    val_dataset = make_dataset(x_val["path"], y_val, shuffle=False, food_groups=food_groups)
    test_dataset = make_dataset(x_test["path"], y_test, shuffle=False, food_groups=food_groups)

    return train_dataset, val_dataset, test_dataset