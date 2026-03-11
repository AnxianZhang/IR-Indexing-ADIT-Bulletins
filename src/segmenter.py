import math
import os

import common.constants as C
from loader import stop_word_parser
from loader import xlm_parser


def _generate_idf_score():
    """
    Generate a file that contains token and its idf
    """

    corpus = xlm_parser.get_corpus_data()
    N = len(corpus["document"])
    df = stop_word_parser.construct_document_frequency()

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

    idf = stop_word_parser.get_idf_data()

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
