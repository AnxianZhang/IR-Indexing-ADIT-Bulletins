import re
from typing import Dict, Any, Tuple, List

from correcteur_ortho import RobustSpellChecker

# ==========================================
# DICTIONNAIRES GLOBAUX
# ==========================================
LOGICAL_OPERATORS = {
    "AND": [
        "et",
        "ainsi que",
        "évoquant",
        "mentionnant",
        "portant sur",
        "parlant",
        "parle",
        "parlent",
        "traitant de",
        "qui contiennent",
        "impliquant",
        "liés à",
        "avec",
        "contenant",
    ],
    "OR": ["ou", "soit"],
    "NOT": ["mais pas", "sans", "ne parlent pas de", "non pas", "ne portent pas sur"],
    "DATE_RANGE": ["entre", "du", "au"],
    "DATE_AFTER": ["après", "à partir de", "depuis"],
    "DATE_BEFORE": ["avant", "jusqu'à"],
    "DATE_EXACT": ["en", "de"],
    "FIELD_SELECTOR": [
        "rubrique",
        "titre contient",
        "titre évoque",
        "provenant de",
        "dans",
    ],
}


# ==========================================
# PARTIE 1 : EXTRACTION DES MÉTADONNÉES
# ==========================================
def extraire_metadonnees(requete: str) -> Tuple[Dict[str, Any], str]:
    """
    Isole les critères de recherche temporels, structurels et de rubriques.
    """
    meta = {
        "rubriques": [],
        "date_min": None,
        "date_max": None,
        "image": None,
        "titre_seulement": False,
    }
    texte_restant = requete

    # 1. RUBRIQUES ADIT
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

    # 2. FILTRES STRUCTURELS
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

    if re.search(r"(?i)titre", texte_restant):
        meta["titre_seulement"] = True
        texte_restant = re.sub(r"(?i)titre", " ", texte_restant)

    # 3. CONTRAINTES TEMPORELLES
    date_pattern = r"([0-9]{2}/[0-9]{2}/[0-9]{4}|[0-9]{1,2}(?:er)?\s+[a-zA-Zûé]+\s+[0-9]{4}|[a-zA-Zûé]+\s+[0-9]{4}|[0-9]{4}|mois\s+de\s+[a-zA-Zûé]+)"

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

    match_exact = re.search(
        r"(?i)(?:en|ann[ée]e|de|du|au|publi[ée]s\s+en|[ée]crits\s+en|dat[ée]s?\s+du|datent\s+du)\s+(?:le\s+)?"
        + date_pattern,
        texte_restant,
    )
    if match_exact and not meta["date_min"]:
        meta["date_min"] = match_exact.group(1).strip()
        meta["date_max"] = match_exact.group(1).strip()
        texte_restant = (
            texte_restant[: match_exact.start()]
            + " "
            + texte_restant[match_exact.end() :]
        )

    texte_restant = re.sub(r"\s+", " ", texte_restant).strip()
    return meta, texte_restant


# ==========================================
# PARTIE 2 : EXTRACTION DES OPÉRATEURS LOGIQUES
# ==========================================
def extraire_operateurs(texte_restant: str) -> Tuple[List[str], str]:
    """
    Identifie les opérateurs booléens (AND, OR, NOT) en utilisant le dictionnaire
    fourni, et les retire de la requête.
    """
    operateurs_trouves = []
    texte_propre = texte_restant

    # On cherche d'abord les NOT, puis OR, puis AND (pour éviter les conflits)
    for op_type in ["NOT", "OR", "AND"]:
        # On trie les expressions par longueur décroissante pour capturer "ne parlent pas de" avant "de"
        expressions = sorted(LOGICAL_OPERATORS[op_type], key=len, reverse=True)
        for expr in expressions:
            # Pattern exact pour encadrer le mot/l'expression
            pattern = r"(?i)\b" + re.escape(expr) + r"\b"
            if re.search(pattern, texte_propre):
                operateurs_trouves.append(op_type)
                texte_propre = re.sub(pattern, " ", texte_propre)

    texte_propre = re.sub(r"\s+", " ", texte_propre).strip()

    # Si aucun opérateur n'est trouvé, le standard dans les moteurs de recherche est 'AND'
    if not operateurs_trouves:
        operateurs_trouves = ["AND"]

    # Déduplication simple pour nettoyer la liste
    operateurs_finaux = []
    for op in operateurs_trouves:
        if not operateurs_finaux or operateurs_finaux[-1] != op:
            operateurs_finaux.append(op)

    return operateurs_finaux, texte_propre


# ==========================================
# PARTIE 3 : TRAITEMENT DES MOTS-CLÉS
# ==========================================
def extraire_et_corriger_mots_cles(
    texte_restant: str, correcteur: RobustSpellChecker
) -> List[str]:
    """
    Récupère les mots restants, supprime le bruit résiduel, puis les corrige/racinise.
    """
    texte_propre = re.sub(r"(?i)\b[ldsqmtnj]['’]", " ", texte_restant)
    texte_propre = re.sub(r"[?!.,;:\"'-]", " ", texte_propre)

    # Le bruit résiduel (verbes d'action, pronoms) qui n'a pas été capturé par LOGICAL_OPERATORS
    bruit_conversationnel = [
        "je",
        "tu",
        "il",
        "nous",
        "vous",
        "ils",
        "le",
        "la",
        "les",
        "un",
        "une",
        "des",
        "du",
        "de",
        "à",
        "au",
        "aux",
        "ce",
        "ces",
        "cette",
        "cet",
        "qui",
        "que",
        "quoi",
        "dont",
        "où",
        "dans",
        "sur",
        "sous",
        "pour",
        "par",
        "a",
        "y",
        "est",
        "sont",
        "ont",
        "voudrais",
        "veux",
        "veut",
        "souhaite",
        "souhaitons",
        "cherche",
        "cherchons",
        "rechercher",
        "recherche",
        "trouver",
        "trouve",
        "trouve-t-on",
        "listez-moi",
        "liste",
        "lister",
        "afficher",
        "donner",
        "donne",
        "retournez",
        "j'aimerais",
        "aimerais",
        "obtenir",
        "voir",
        "avoir",
        "quels",
        "quelles",
        "quel",
        "quelle",
        "tous",
        "tout",
        "toutes",
        "article",
        "articles",
        "bulletin",
        "bulletins",
        "mot",
        "mots",
        "terme",
        "termes",
        "provenant",
        "datant",
        "datés",
        "datent",
        "écrits",
        "publiés",
        "parus",
        "ville",
        "domaine",
        "projet",
        "propos",
        "fois",
    ]

    pattern_bruit = r"(?i)\b(" + "|".join(bruit_conversationnel) + r")\b"
    texte_propre = re.sub(pattern_bruit, " ", texte_propre)
    texte_propre = re.sub(r"\s+", " ", texte_propre).strip()

    if texte_propre:
        mots_corriges_et_racinises = correcteur.process_query(texte_propre)
    else:
        mots_corriges_et_racinises = []

    mots_valides = [
        mot for mot in mots_corriges_et_racinises if not mot.startswith("[")
    ]
    return mots_valides
