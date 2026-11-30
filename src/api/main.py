from fastapi import FastAPI

app = FastAPI(title="NutriScope API")

@app.get("/products/{code}")
def get_product(code: str) -> dict:
    """Renvoie la fiche d'un produit (placeholder)."""
    return {"code": code, "product_name": "Produit factice"}