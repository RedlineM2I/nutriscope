# Image de l'API NutriScope : FastAPI servie par uvicorn.
# Python 3.12 comme le reste du projet (le schéma indique 3.14).
FROM python:3.12-slim

# uv : installe les paquets bien plus vite que pip. On copie seulement son exécutable.
COPY --from=ghcr.io/astral-sh/uv:0.13.7 /uv /usr/local/bin/uv

WORKDIR /app

# Dépendances d'abord : cette couche reste en cache tant que requirements.txt ne change pas.
COPY requirements.txt .
RUN uv pip install --system --no-cache -r requirements.txt

# Le code en dernier : le modifier ne reconstruit que cette couche.
COPY main.py .

# 0.0.0.0 : écouter sur toutes les interfaces, sinon l'API n'est joignable que dans son conteneur.
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
