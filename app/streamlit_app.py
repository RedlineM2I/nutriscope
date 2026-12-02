"""Application Nutriscope : app avec Streamlit et interface front (TP 24).

Lancement : `uv run streamlit run app/streamlit_app.py`. L'app ne parle qu'à l'API, jamais avec la DB ni au modèle
"""

import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000" # L'adresse de l'API qui peut changer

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
        try:
            response = requests.get(f"{API_URL}/products/{product_code}", timeout=5)
        except (requests.ConnectionError, requests.Timeout):
            st.error("Le service ne répond pas pour le moment. Réessayez dans quelques secondes.")
            st.stop()

    if response.status_code == 200:
        st.write(response.json())
    elif response.status_code == 404:
        st.warning("Le code produit n'a pas été trouvé. Veuillez vérifier la saisie.")
    elif response.status_code == 422:
        st.warning("Le code n'est pas conforme (entre 8 et 20 caractères numériques). Veuillez corriger votre saisie.")
    else:
        st.warning("Le service ne répond pas pour le moment. Réessayez dans quelques secondes.")
