"""API NutriScope : point d'entrée FastAPI (squelette, routes métier à écrire)."""

import os
from pathlib import Path

from fastapi import FastAPI

# Charge la clé API système Phoenix générée par phoenix-init (si montée dans /run/secrets).
_PHOENIX_KEY_FILE = Path("/run/secrets/phoenix_api_key")
if _PHOENIX_KEY_FILE.is_file():
    os.environ.setdefault("PHOENIX_API_KEY", _PHOENIX_KEY_FILE.read_text(encoding="utf-8").strip())

app = FastAPI(title="NutriScope API")


@app.get("/health")
def health() -> dict[str, str]:
    """Indique que l'API répond (utilisé par le healthcheck Docker)."""
    return {"status": "ok"}
