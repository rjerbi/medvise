from fpdf import FPDF
from datetime import datetime
import numpy as np
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score
import google.generativeai as genai
from textwrap import wrap
import os

# === Paths ===
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static", "accounts")
LOGO_PATH = os.path.join(STATIC_DIR, "medvice_logo.png")
CACHET_PATH = os.path.join(STATIC_DIR, "cachet_temp.png")


# === Nettoyage des caractères pour éviter FPDFException ===
def nettoyer_texte(txt):
    return txt.encode("latin-1", errors="ignore").decode("latin-1")

# === Générateur de PDF propre ===
def generer_pdf_bilan(data, pdf_path):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    bleu_fonce = (0, 51, 102)
    gris_clair = (240, 240, 240)

    # --- Logo ---
    if os.path.exists(LOGO_PATH):
        pdf.image(LOGO_PATH, x=10, y=8, w=20)

    # --- Titre principal ---
    pdf.set_xy(35, 10)
    pdf.set_fill_color(*bleu_fonce)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 15, "Medvice - BILAN MÉDICAL", ln=1, fill=True, align="C")
    pdf.ln(10)

    # --- Date ---
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 10, f"Date : {datetime.now().strftime('%d/%m/%Y')}", ln=1)
    pdf.ln(5)

    # --- Section 1 ---
    pdf.set_fill_color(*gris_clair)
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "1. Informations Générales", ln=1, fill=True)

    infos = data["infos"]
    pdf.set_font("Arial", "", 12)
    info_items = [
        ("Nom du bébé", infos.get("nom_bebe", "Non détecté")),
        ("Date de naissance", infos.get("date_naissance", "Non détectée")),
        ("Date de la mesure", infos.get("date_mesure", "Non détectée")),
        ("Âge (en mois)", infos.get("age_mois", "Non détecté")),
        ("Source du document", data["image_name"])
    ]
    for label, value in info_items:
        pdf.cell(60, 8, f"{label} :", border=0)
        pdf.cell(0, 8, str(value), ln=1)

    # --- Section 2 ---
    pdf.ln(5)
    pdf.set_fill_color(*gris_clair)
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "2. Résultats Médicaux", ln=1, fill=True)

    pdf.set_font("Arial", "", 12)
    med_items = [
        ("Poids", f"{data.get('poids', 'N/A')} kg"),
        ("Taille", f"{data.get('taille', 'N/A')} cm"),
        ("IMC calculé", f"{data.get('imc', 'N/A')}"),
        ("Classification pondérale", data.get('etat_poids', 'Non déterminé'))
    ]
    for label, value in med_items:
        pdf.cell(60, 8, f"{label} :", border=0)
        pdf.cell(0, 8, str(value), ln=1)

    # --- Section 3 : Contenu du carnet de vaccination ---
    pdf.ln(5)
    pdf.set_fill_color(*gris_clair)
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "3. Contenu du carnet de vaccination", ln=1, fill=True)

    pdf.set_font("Arial", "", 12)
    texte_corrige = data.get("texte_corrige", "Aucun texte extrait.")
    MAX_LINE_LENGTH = 100
    lignes_texte = wrap(nettoyer_texte(texte_corrige.replace('\n', ' ')), MAX_LINE_LENGTH)
    for ligne in lignes_texte:
        pdf.cell(0, 8, ligne, ln=1)

    # --- Section 4 : Conseils Médicaux ---
    pdf.ln(5)
    pdf.set_fill_color(*gris_clair)
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "4. Conseils Médicaux", ln=1, fill=True)

    pdf.set_font("Arial", "", 12)
    for conseil in data.get('conseils', []):
        try:
            texte = nettoyer_texte(conseil.replace('\n', ' ').replace('\r', ' '))
            lignes = wrap(texte, MAX_LINE_LENGTH)
            for i, ligne in enumerate(lignes):
                prefixe = "* " if i == 0 else "  "
                pdf.cell(0, 8, prefixe + ligne, ln=1)
        except Exception:
            pdf.cell(0, 8, "* [Erreur d'affichage du conseil]", ln=1)

    # --- Section 5 : Informations Techniques ---
    pdf.ln(5)
    pdf.set_fill_color(*gris_clair)
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "5. Informations Techniques", ln=1, fill=True)

    pdf.set_font("Arial", "", 12)
    tech_items = [
        ("Modèle utilisé", "Random Forest"),
        ("Précision du modèle", f"{data.get('acc', 0):.2f}"),
        ("Rappel du modèle", f"{data.get('rec', 0):.2f}")
    ]
    for label, value in tech_items:
        pdf.cell(60, 8, f"{label} :", border=0)
        pdf.cell(0, 8, str(value), ln=1)

    # --- Signature ---
    pdf.ln(10)
    pdf.set_font("Arial", "I", 10)
    pdf.cell(0, 5, "Cachet et signature :", ln=1)

    if os.path.exists(CACHET_PATH):
        pdf.image(CACHET_PATH, x=50, y=pdf.get_y(), w=30)
        pdf.ln(15)
    else:
        pdf.cell(0, 8, "[Cachet manquant]", ln=1)

    # --- Pied de page ---
    pdf.set_y(-30)
    pdf.set_font("Arial", "I", 8)
    pdf.cell(0, 10, f"Document généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}", 0, 0, "C")

    pdf.output(pdf_path)


# === IMC Calculation ===
def calcul_imc(poids, taille_cm):
    if poids is None or taille_cm is None:
        return None
    return round(poids / ((taille_cm / 100) ** 2), 2)


# === IA - Modèle Random Forest ===
MODEL_PATH = "modele_rf_naissance.pkl"

def entrainer_modele_rf():
    X, y = [], []
    for _ in range(1000):
        poids = np.random.uniform(1.5, 5.5)
        taille = np.random.uniform(40, 60)
        imc = poids / ((taille / 100) ** 2)
        if poids < 2.5:
            label = "sous-poids"
        elif poids > 4.2:
            label = "surpoids"
        else:
            label = "poids normal"
        X.append([poids, taille, imc])
        y.append(label)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    clf = RandomForestClassifier()
    clf.fit(X_train, y_train)
    y_pred = clf.predict(X_test)

    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, average='weighted')
    rec = recall_score(y_test, y_pred, average='weighted')

    print(" Modèle Random Forest entraîné.")
    joblib.dump(clf, MODEL_PATH)
    return acc, prec, rec


def classer_etat_poids_rf(poids, taille, imc):
    if None in [poids, taille, imc]:
        return "inconnu"
    clf = joblib.load(MODEL_PATH)
    return clf.predict([[poids, taille, imc]])[0]


# === IA - Conseils médicaux ===
def generer_conseils_medicaux_ia(poids, taille, imc, etat_poids):
    model = genai.GenerativeModel(model_name="gemini-1.5-flash")
    prompt = f"""
Tu es un pédiatre. Voici les données du bébé :
Poids: {poids} kg, Taille: {taille} cm, IMC: {imc}, État: {etat_poids}.
Donne des conseils simples, professionnels et rassurants pour les parents.
"""
    response = model.generate_content(prompt)
    lignes = response.text.strip().split('\n')
    lignes_uniques = []
    for ligne in lignes:
        ligne_strip = ligne.strip()
        if ligne_strip and ligne_strip not in lignes_uniques:
            lignes_uniques.append(ligne_strip)
    return lignes_uniques
