"""API NutriScope : fiche produit, Nutri-Score, substituts et assistant (TP 23).

Lancement : `uv run uvicorn src.api.main:app --reload`, doc sur /docs.
"""
from fastapi import FastAPI, Path, HTTPException
from sqlalchemy import text
from src.db_psql.connection import get_engine


# Chiffres uniquement, de 8 à 20 : EAN-8, EAN-13 et codes internes Open Food Facts
# (longueurs constatées sur les données). Une chaîne, pour garder les zéros de tête.
CODE_PATTERN = r"^\d{8,20}$"
app = FastAPI(title="NutriScope API")

# Créé une seule fois : son pool de connexions est réutilisé d'une requête à l'autre.
engine = get_engine()

def find_product(code: str) -> dict | None:
    """Lit en base la fiche d'un produit : identité, catégorie et valeurs nutritionnelles.

    Args:
        code: code-barres du produit, zéros de tête compris.

    Returns:
        Les colonnes du produit sous forme de dict, ou None si le code est inconnu.
    """
    query = text("""SELECT 
                 p.id, p.code, 
                 p.product_name, 
                 c.name as category_name, 
                 nv.energy_kcal_100g, nv.fat_100g, 
                 nv.sugars_100g, nv.salt_100g 
                 FROM products p LEFT JOIN categories c ON p.main_category = c.id 
                 LEFT JOIN nutritional_values nv ON p.id = nv.product_id 
                 WHERE p.code = :code""")
    with engine.connect() as conn:
        row = conn.execute(query, {"code": code}).mappings().first()
    if row is None:
        return None 
    return dict(row)

@app.get("/products/{code}")
def get_product(code: str = Path(pattern=CODE_PATTERN)) -> dict:
    """Renvoie la fiche d'un produit lue en base.

    Args:
        code: code-barres du produit ; un code mal formé est refusé en 422 par FastAPI.

    Returns:
        La fiche du produit.

    Raises:
        HTTPException: 404 si aucun produit ne porte ce code.
    """
    product = find_product(code)
    if product is None:
        raise HTTPException(status_code=404, detail=f"Le code {code} n'a pas été trouvé")
    product.pop("id")
    for key, value in product.items():
        if isinstance(value, float):
            product[key] = round(value, 1)
    return product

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


