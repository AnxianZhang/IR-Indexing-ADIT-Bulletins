import math
import os

import common.constants as C
import loader.stop_word_parser as swp
import loader.xlm_parser as xlmp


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
