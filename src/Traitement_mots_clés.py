import re
from typing import List
from correcteur_ortho import RobustSpellChecker


def extraire_et_corriger_mots_cles(
    texte_restant: str, correcteur: RobustSpellChecker
) -> List[str]:
    """
    Nettoie chirurgicalement la requête des mots de liaison, pronoms et verbes
    pour ne conserver que les mots-clés, qui sont ensuite corrigés.
    """
    # 1. Nettoyage de la ponctuation et des apostrophes (l', d', qu', s', m', t', n', j')
    texte_propre = re.sub(r"(?i)\b[ldsqmtnj]['’]", " ", texte_restant)
    texte_propre = re.sub(r"[?!.,;:\"'-]", " ", texte_propre)

    # 2. Liste exhaustive du bruit basé sur l'annexe du TD5
    bruit_conversationnel = [
        # Pronoms et articles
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
        # Mots de liaison (On les ignore ici car ils relèvent de la Partie 2 du TD)
        "et",
        "ou",
        "soit",
        "mais",
        "non",
        "pas",
        "sans",
        "ni",
        "car",
        "or",
        "donc",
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
        "avec",
        "a",
        "y",
        "est",
        "sont",
        "ont",
        # Verbes et requêtes conversationnelles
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
        # Terminologie contextuelle inutile pour le sens
        "article",
        "articles",
        "bulletin",
        "bulletins",
        "titre",
        "contenu",
        "mot",
        "mots",
        "terme",
        "termes",
        # Verbes de liaison sémantique
        "parlant",
        "parlent",
        "parle",
        "traitant",
        "traitent",
        "évoquant",
        "évoquent",
        "évoque",
        "contenant",
        "contiennent",
        "contient",
        "possédant",
        "possèdent",
        "possède",
        "mentionnant",
        "mentionnent",
        "mentionne",
        "cité",
        "impliquant",
        "concernent",
        "concerne",
        "portant",
        "portent",
        "relatifs",
        "liées",
        "lié",
        "liés",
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

    # Construction de la regex dynamique pour effacer ces mots exacts
    pattern_bruit = r"(?i)\b(" + "|".join(bruit_conversationnel) + r")\b"
    texte_propre = re.sub(pattern_bruit, " ", texte_propre)

    # Nettoyage des espaces multiples
    texte_propre = re.sub(r"\s+", " ", texte_propre).strip()

    # 3. Appel au correcteur orthographique du TD4 (si la chaîne n'est pas vide)
    if texte_propre:
        mots_corriges_et_racinises = correcteur.process_query(texte_propre)
    else:
        mots_corriges_et_racinises = []

    # 4. Filtrage final (on retire les mots totalement inconnus taggés avec un '?')
    mots_valides = [
        mot for mot in mots_corriges_et_racinises if not mot.startswith("[")
    ]

    return mots_valides


if __name__ == "__main__":
    # Simulation du correcteur
    lexique_test = {"innovation": "innov", "chimie": "chimi", "robot": "robot"}
    mon_correcteur = RobustSpellChecker(lexique_test)

    # Le texte restant après le passage de l'extraction_metadonnees.py
    reste = "Je voudrais les articles qui parlent d'innovtion ou de la chimie"
    print(extraire_et_corriger_mots_cles(reste, mon_correcteur))
