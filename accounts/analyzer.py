import os
from .gemini import (
    prep_image,
    extract_text_from_image,
    corriger_texte_brut_ia,
    extraire_infos_structurees_ia,
)
from .utils import (
    calcul_imc,
    entrainer_modele_rf,
    classer_etat_poids_rf,
    generer_conseils_medicaux_ia,
)

def analyser_image(image_path):
    acc, prec, rec = entrainer_modele_rf()
    sample_file = prep_image(image_path)
    texte_brut = extract_text_from_image(sample_file)
    texte_corrige = corriger_texte_brut_ia(texte_brut)
    infos = extraire_infos_structurees_ia(texte_corrige)

    poids = infos.get("poids_kg")
    taille = infos.get("taille_cm")
    imc = calcul_imc(poids, taille)
    etat_poids = classer_etat_poids_rf(poids, taille, imc)
    conseils = generer_conseils_medicaux_ia(poids, taille, imc, etat_poids)

    return {
        "image_name": os.path.basename(image_path),
        "texte_brut": texte_brut,
        "texte_corrige": texte_corrige,
        "infos": infos,
        "poids": poids,
        "taille": taille,
        "imc": imc,
        "etat_poids": etat_poids,
        "conseils": conseils,
        "acc": acc,
        "prec": prec,
        "rec": rec
    }
