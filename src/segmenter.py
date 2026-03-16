import math
import os
import re

import common.constants as C
import loader.stop_word_parser as swp
import loader.xlm_parser as xlmp


def _extract_token(corpus):
    """
    Extract tokens from a corpus :
        - accents and punctuation, are removed
        - uppercase are replaced in lowercase

    :param corpus: corpus
    """

    with open(C.TOKEN_FILE, "w", encoding="utf-8") as f:
        for doc in corpus.get("document", []):
            article_id = doc.get("article", "").strip()
            title = doc.get("titre", "")
            text = doc.get("texte", "")

            words = re.findall(r"\b[a-zàâçéèêëîïôûùüÿñ]+\b", f"{title} {text}".lower())

            for word in words:
                f.write(f"{article_id}\t{word}\n")


def _calcul_tf():
    """
    Calculate token frequencies using the Template Method class
    """

    tf_builder = swp.TermFrequencyBuilder()
    counter = tf_builder.get_data()

    with open(C.TF_FILE, "w", encoding="utf-8") as f:
        for (doc_id, word), count in counter.items():
            f.write(f"{doc_id}\t{word}\t{count}\n")


def _generate_idf_score(corpus):
    """
    Generate a file that contains token and its idf
    """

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
    corpus = xlmp.get_corpus_data()

    _extract_token(corpus)
    _calcul_tf()
    _generate_idf_score(corpus)
    _generate_tfidf_scores()
