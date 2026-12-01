"""API NutriScope : fiche produit, Nutri-Score, substituts et assistant (TP 23).

Lancement : `uv run uvicorn src.api.main:app --reload`, doc sur /docs.
"""
from fastapi import FastAPI, Path

CODE_PATTERN = r"^\d{8,20}$" # EAN-8 à EAN-13 + cide subterbes Open Food Facts = entre 8 et 20 chiffres dans le coe
app = FastAPI(title="NutriScope API")

@app.get("/products/{code}")
def get_product(code: str = Path(pattern=CODE_PATTERN)) -> dict:
    """Renvoie la fiche d'un produit (placeholder)."""
    return {"code": code, "product_name": "Produit factice"}

@app.get("/products/{code}/score")
def get_score(code: str = Path(pattern=CODE_PATTERN)) -> dict:
    """Renvoie le score d'un produit (placeholder)."""
    return {"code": code, "product_name": "Produit factice", "nutriscore_grade": "a"}

@app.get("/products/{code}/substitutes")
def get_substitutes(code: str = Path(pattern=CODE_PATTERN)) -> dict:
    """Renvoie la liste des produits de substitution au produit `code` (placeholder)."""
    return {"code": code, "products": [{"product_name": "Produit substitut", "code": "test1"}, {"product_name": "Produit substitut 2", "code": "test2"},]}

@app.post("/assistant")
def post_assistant() -> dict:
    """Renvoie la réponse de l'assistant (placeholder)."""
    return {"message": "Réponse factice de l'assistant"}