# Image du pipeline NutriScope (parquet brut → PostgreSQL / exports ML).
# Lancée à la demande : docker compose run --rm pipeline --load_database
FROM python:3.12-slim

# uv : installe les paquets bien plus vite que pip. On copie seulement son exécutable.
COPY --from=ghcr.io/astral-sh/uv:0.13.7 /uv /usr/local/bin/uv

WORKDIR /nutriscope

# Dépendances d'abord : cette couche reste en cache tant que requirements.txt ne change pas.
COPY requirements.txt .
RUN uv pip install --system --no-cache -r requirements.txt

# Le code en dernier. data/ et docs/data/ ne sont pas copiés : ils sont montés par compose.yml.
COPY src/ src/

# "docker compose run --rm pipeline --clean" ajoute --clean à cette commande.
ENTRYPOINT ["python", "-m", "src.pipeline"]
