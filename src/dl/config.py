"""Configuration du module de classification d'images par apprentissage profond."""

from pathlib import Path

# Chemins de base résolus indépendamment du répertoire courant d'exécution
DL_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = DL_DIR.parents[1]

SEED = 42
IMG_SIZE = (224, 224)
BATCH_SIZE = 32

IMAGES_DIR = PROJECT_ROOT / "data" / "images"
MODELS_DIR = DL_DIR / "models"

# Ordre alphabétique figé : source de vérité unique entre entraînement et inférence
FOOD_GROUPS = sorted(
    ["yaourts", "jus", "charcuteries", "pizzas", "biscuits", "fromages"]
)
NUM_CLASSES = len(FOOD_GROUPS)