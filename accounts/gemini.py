# accounts/gemini.py

import google.generativeai as genai
import json
import os
from dotenv import load_dotenv

# Load the .env file (adjust path if needed)
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '.env'))

# Access the API key from env variable
API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=API_KEY)

def nettoyer_json_response(texte):
    texte = texte.strip()
    if texte.startswith("```json"):
        texte = texte[len("```json"):].strip()
    if texte.endswith("```"):
        texte = texte[:-3].strip()
    return texte

def prep_image(image_path):
    return genai.upload_file(path=image_path, display_name=os.path.basename(image_path))

def extract_text_from_image(image_file):
    model = genai.GenerativeModel("gemini-1.5-flash")
    response = model.generate_content([image_file, "Extract the handwritten text in structured format."])
    return response.text.strip()

def corriger_texte_brut_ia(texte_brut):
    model = genai.GenerativeModel("gemini-1.5-flash")
    prompt = f"""
Tu es un expert médical. Corrige le texte suivant extrait d'une ordonnance :
---
{texte_brut}
---
Donne uniquement la version corrigée sans balise ni explication.
"""
    return model.generate_content(prompt).text.strip()

def extraire_infos_structurees_ia(texte_corrige):
    model = genai.GenerativeModel("gemini-1.5-flash")
    prompt = f"""
Extrais les informations suivantes dans un JSON :
- poids_kg
- taille_cm
- age_mois
- date_mesure
- nom_bebe
- date_naissance
- autres infos

Texte :
{texte_corrige}
"""
    reponse = model.generate_content(prompt).text
    json_text = nettoyer_json_response(reponse)
    try:
        return json.loads(json_text)
    except json.JSONDecodeError:
        return {}
