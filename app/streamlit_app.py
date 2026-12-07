"""Application Nutriscope : app avec Streamlit et interface front (TP 24).

Lancement : `uv run streamlit run app/streamlit_app.py`. L'app ne parle qu'à l'API, jamais avec la DB ni au modèle
"""

import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000" # L'adresse de l'API qui peut changer
TIMEOUT_SECONDS = 5 # Durée en secondes du timeout pour les requêtes API

def call_api(path: str) -> requests.Response | None:
    """Envoie une requête GET à l'API et renvoie sa réponse.

    Seules les erreurs réseau sont rattrapées : un bug du code doit rester visible.

    Args:
        path: chemin de la route, **sans `/` au début** (la fonction l'ajoute),
            ex. 'products/0000112302660/score'.

    Returns:
        La réponse de l'API, quel que soit son code HTTP (200, 404, 422, 500…),
        ou None si l'API est injoignable ou ne répond pas avant TIMEOUT_SECONDS.
    """
    response = None
    try:
        response = requests.get(f"{API_URL}/{path}", timeout=TIMEOUT_SECONDS)
    except (requests.ConnectionError, requests.Timeout):
        pass
    return response


st.set_page_config(page_title="Nutriscope", layout="wide")
st.title(body="Nutriscope")
st.caption(body="Que mangez-vous aujourd'hui ?")
product_code = st.text_input(label="Rechercher un produit (par code)",
                             placeholder="Les 13 chiffres sous le code-barres")

if st.button(label="Rechercher"):
    if not product_code:
        st.warning("Saisissez un code-barres avant de lancer la recherche.")
        st.stop()
    with st.spinner("Recherche en cours..."):
        response = call_api(f"products/{product_code}")
    if response is None:
        st.error("Le service ne répond pas pour le moment. Réessayez dans quelques secondes.")
    elif response.status_code == 200:
        product = response.json()
        st.subheader(body=product["product_name"] or "Nom de produit inconnu")
        st.caption(body=f'{product["category_name"] or "Catégorie inconnue"} · {product["code"]}')
        col_left, col_right = st.columns(2)

        with col_left:
            with st.spinner("Calcul du score..."):
                score_response = call_api(f"products/{product_code}/score")

            if score_response is None:
                st.error("Score indisponible pour le moment.")
            elif score_response.status_code == 200:
                st.metric(label="Nutri-Score", value=score_response.json()["nutriscore_grade"].upper())
                st.caption("Score de démonstration : le modèle n'est pas encore branché")
            else:
                st.error("Score indisponible pour le moment.")

        with col_right:
            with st.spinner("Recherche des substituts..."):
                substitute_response = call_api(f"products/{product_code}/substitutes")

            if substitute_response is None:
                st.error("Alternatives indisponibles pour le moment.")
            elif substitute_response.status_code == 200:
                substitutes = substitute_response.json()["products"]
                st.subheader("Mieux noté dans le même rayon")
                if not substitutes:
                    st.info("Aucune alternative n'a été trouvée")
                else:
                    for substitute in substitutes:
                        st.text(f'{substitute["product_name"]} · {substitute["code"]}')
                    st.caption("Données de démonstration : alternatives fictives en attendant la véritable route")
            else:
                st.error("Alternatives indisponibles pour le moment.")

            st.metric(label="Énergie (kcal/100g)", value=product["energy_kcal_100g"])
            st.metric(label="Matières grasses (g/100g)", value=product["fat_100g"])
            st.metric(label="Sucres (g/100g)", value=product["sugars_100g"])
            st.metric(label="Sel (g/100g)", value=product["salt_100g"])
    elif response.status_code == 404:
        st.warning("Le code produit n'a pas été trouvé. Veuillez vérifier la saisie.")
    elif response.status_code == 422:
        st.warning("Le code n'est pas conforme (entre 8 et 20 caractères numériques). Veuillez corriger votre saisie.")
    else:
        st.error("Le service ne répond pas pour le moment. Réessayez dans quelques secondes.")
