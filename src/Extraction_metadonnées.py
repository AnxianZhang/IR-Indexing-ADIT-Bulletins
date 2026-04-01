import re
from typing import Dict, Any, Tuple


def extraire_metadonnees(requete: str) -> Tuple[Dict[str, Any], str]:
    """
    Extrait les métadonnées ultra-complexes d'une requête en langage naturel
    (basé sur l'intégralité des exemples de l'ADIT).
    """
    meta = {
        "rubriques": [],
        "date_min": None,
        "date_max": None,
        "image": None,
        "titre_seulement": False,
    }
    texte_restant = requete

    # --- 1. RUBRIQUES ADIT ---
    # Dictionnaire des motifs (clés) vers le nom officiel de la rubrique (valeurs)
    rubriques_adit = {
        r"focus": "Focus",
        r"horizons?\s+enseignement": "Horizons Enseignement",
        r"en\s+direct\s+des\s+laboratoires": "En direct des laboratoires",
        r"actualit[ée]s?\s+innovations?": "Actualités Innovations",
        r"[aà]\s+lire": "A lire",
        r"(?:[\w]+\s+)?[ée]v[èé]nements?": "Evénement",
    }

    for pattern, nom_officiel in rubriques_adit.items():
        if re.search(pattern, texte_restant, re.IGNORECASE):
            meta["rubriques"].append(nom_officiel)
            texte_restant = re.sub(pattern, " ", texte_restant, flags=re.IGNORECASE)

    # Effacer le mot "rubrique" qui traîne souvent seul après l'extraction
    texte_restant = re.sub(r"(?i)\brubriques?\b", " ", texte_restant)

    # --- 2. FILTRES STRUCTURELS ---
    # Images
    if re.search(r"(?i)(?:sans|pas\s+d[\'\’])images?", texte_restant):
        meta["image"] = False
        texte_restant = re.sub(r"(?i)(?:sans|pas\s+d[\'\’])images?", " ", texte_restant)
    elif re.search(
        r"(?i)(?:avec|contenant|poss[ée]dant|ont)\s+(?:une\s+|des\s+)?images?",
        texte_restant,
    ):
        meta["image"] = True
        texte_restant = re.sub(
            r"(?i)(?:avec|contenant|poss[ée]dant|ont)\s+(?:une\s+|des\s+)?images?",
            " ",
            texte_restant,
        )

    # Titre seulement
    if re.search(r"(?i)titre", texte_restant):
        meta["titre_seulement"] = True
        texte_restant = re.sub(r"(?i)titre", " ", texte_restant)

    # --- 3. CONTRAINTES TEMPORELLES ---
    # Pattern universel pour capturer: 2014 | 3 mars 2013 | 30/08/2011 | mois de juin | novembre 2011
    date_pattern = r"([0-9]{2}/[0-9]{2}/[0-9]{4}|[0-9]{1,2}(?:er)?\s+[a-zA-Zûé]+\s+[0-9]{4}|[a-zA-Zûé]+\s+[0-9]{4}|[0-9]{4}|mois\s+de\s+[a-zA-Zûé]+)"

    # a. Entre [Date] et [Date]
    match_entre = re.search(
        r"(?i)entre\s+(?:le\s+)?" + date_pattern + r"\s+et\s+(?:le\s+)?" + date_pattern,
        texte_restant,
    )
    if match_entre:
        meta["date_min"] = match_entre.group(1).strip()
        meta["date_max"] = match_entre.group(2).strip()
        texte_restant = (
            texte_restant[: match_entre.start()]
            + " "
            + texte_restant[match_entre.end() :]
        )

    # b. Après / A partir de [Date]
    match_apres = re.search(
        r"(?i)(?:apr[èe]s|[àa]\s+partir\s+de)\s+(?:le\s+)?" + date_pattern,
        texte_restant,
    )
    if match_apres:
        meta["date_min"] = match_apres.group(1).strip()
        texte_restant = (
            texte_restant[: match_apres.start()]
            + " "
            + texte_restant[match_apres.end() :]
        )

    # c. Date ponctuelle : en, année, de, du, publiés en...
    match_exact = re.search(
        r"(?i)(?:en|ann[ée]e|de|du|au|publi[ée]s\s+en|[ée]crits\s+en|dat[ée]s?\s+du|datent\s+du)\s+(?:le\s+)?"
        + date_pattern,
        texte_restant,
    )
    if (
        match_exact and not meta["date_min"]
    ):  # On n'écrase pas si un "entre" a déjà été trouvé
        meta["date_min"] = match_exact.group(1).strip()
        meta["date_max"] = match_exact.group(1).strip()
        texte_restant = (
            texte_restant[: match_exact.start()]
            + " "
            + texte_restant[match_exact.end() :]
        )

    # Nettoyage final des espaces multiples
    texte_restant = re.sub(r"\s+", " ", texte_restant).strip()
    return meta, texte_restant


if __name__ == "__main__":
    test = "Je veux les articles de la rubrique Focus et évènement publiés entre le 3 mars 2013 et 30/08/2013 avec des images dont le titre contient le mot innovation."
    print(extraire_metadonnees(test))
