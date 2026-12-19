"""Initialisation one-shot d'une clé API système Phoenix pour l'API NutriScope.

Exécuté par le service Docker `phoenix-init` :
- Si une clé existe déjà dans /secrets/phoenix_api_key et est toujours acceptée par Phoenix,
  la réutilise (idempotent).
- Sinon, crée une clé système via PHOENIX_ADMIN_SECRET et l'enregistre dans le volume partagé.
- Si HOST_ENV_FILE est défini (ex. /host/.env), synchronise aussi PHOENIX_API_KEY dedans
  pour que les scripts locaux (hors Docker) fonctionnent sans manipulation manuelle.
"""

import json
import os
import pathlib
import re
import urllib.error
import urllib.request

PHOENIX_URL = os.environ.get("PHOENIX_URL", "http://phoenix:6006")
ADMIN_SECRET = os.environ["PHOENIX_ADMIN_SECRET"]
KEY_FILE = pathlib.Path(os.environ.get("PHOENIX_KEY_FILE", "/secrets/phoenix_api_key"))
HOST_ENV_FILE = os.environ.get("HOST_ENV_FILE")


def is_key_valid(api_key: str) -> bool:
    """Vérifie auprès de Phoenix si la clé API est encore valide."""
    req = urllib.request.Request(
        f"{PHOENIX_URL}/v1/projects",
        headers={"Authorization": f"Bearer {api_key}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=5):
            return True
    except urllib.error.HTTPError as exc:
        if exc.code == 401:
            return False
        raise


def create_system_api_key() -> str:
    """Crée une nouvelle clé API système via le secret administrateur."""
    payload = json.dumps(
        {
            "data": {
                "name": "nutriscope-api",
                "description": "Clé système générée automatiquement par phoenix-init",
            }
        }
    ).encode()
    req = urllib.request.Request(
        f"{PHOENIX_URL}/v1/system/api_keys",
        data=payload,
        headers={
            "Authorization": f"Bearer {ADMIN_SECRET}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read())["data"]["key"]


def sync_env_file(env_path: pathlib.Path, api_key: str) -> None:
    """Met à jour (ou ajoute) PHOENIX_API_KEY dans le fichier .env de l'hôte."""
    if not env_path.is_file():
        return
    content = env_path.read_text(encoding="utf-8")
    pattern = re.compile(r"^PHOENIX_API_KEY=.*$", re.MULTILINE)
    new_line = f"PHOENIX_API_KEY={api_key}"
    if pattern.search(content):
        updated = pattern.sub(new_line, content, count=1)
    else:
        sep = "" if (not content or content.endswith("\n")) else "\n"
        updated = f"{content}{sep}{new_line}\n"
    if updated != content:
        env_path.write_text(updated, encoding="utf-8")
        print(f"PHOENIX_API_KEY synchronisée dans {env_path}.")


def main() -> None:
    key: str | None = None
    if KEY_FILE.exists():
        existing_key = KEY_FILE.read_text(encoding="utf-8").strip()
        if existing_key and is_key_valid(existing_key):
            print("Clé API Phoenix déjà présente et valide.")
            key = existing_key

    if key is None:
        key = create_system_api_key()
        KEY_FILE.parent.mkdir(parents=True, exist_ok=True)
        KEY_FILE.write_text(key, encoding="utf-8")
        os.chmod(KEY_FILE, 0o600)
        print("Clé API système Phoenix créée et enregistrée.")

    if HOST_ENV_FILE:
        sync_env_file(pathlib.Path(HOST_ENV_FILE), key)


if __name__ == "__main__":
    main()
