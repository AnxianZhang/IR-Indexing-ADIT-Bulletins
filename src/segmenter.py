import math
import os
from collections import Counter
import re

import common.constants as C
import loader.stop_word_parser as swp
import loader.xlm_parser as xlmp


def _token(xml_content, output_file):
    racine = ET.fromstring(xml_content)

    with open(output_file, 'w', encoding='utf-8') as f:
        for doc in racine.findall('document'):
            article_id = doc.findtext('article', default='').strip()
            title = doc.findtext('titre', default='')
            texte = doc.findtext('texte', default='')

            words = re.findall(r'\b[a-zàâçéèêëîïôûùüÿñ]+\b', f"{title} {texte}".lower())

            for word in words:
                f.write(f"{article_id}\t{word}\n")


def _calcul_tf(fichier_tokens, output_file):
    comptages = Counter()

    with open(fichier_tokens, 'r', encoding='utf-8') as f:
        for ligne in f:
            parts = ligne.strip().split('\t')
            if len(parts) == 2:
                comptages[(parts[0], parts[1])] += 1

    with open(output_file, 'w', encoding='utf-8') as f:
        for (doc_id, word), tf_brut in comptages.items():
            f.write(f"{doc_id}\t{word}\t{tf_brut}\n")




def _generate_idf_score():
    """
    Generate a file that contains token and its idf
    """

    corpus = xlmp.get_corpus_data()
    N = len(corpus["document"])
    df = swp.TokenFrequencyInOneDocument().get_data()

    if not os.path.exists(C.OUTPUT_DIR):
        os.mkdir(C.OUTPUT_DIR)

    with open(C.IDF_FILE, "w", encoding="utf-8") as file:
        for token, freq in df.items():
            idf = math.log10(N / freq)
            file.write(token + "\t" + str(idf) + "\n")


def _generate_tfidf_scores():
    """
    Generate a file that contains token and its tfidf
    """

    idf = swp.IdfData().get_data()

    with open(C.TF_FILE, "r", encoding="utf-8") as file, open(
        C.TFIDF_FILE, "w", encoding="utf-8"
    ) as output_file:
        for line in file:
            document_id, token, tf = line.split("\t")
            tfidf = float(tf) * idf[token]

            output_file.write(document_id + "\t" + token + "\t" + str(tfidf) + "\n")


def segment():
    # 1. extract token
    # 2. tf
    _generate_idf_score()
    _generate_tfidf_scores()
