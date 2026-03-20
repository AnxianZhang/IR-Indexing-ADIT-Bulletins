import math
import os
import re

import common.constants as C
import loader.stop_word_parser as swp
import loader.xlm_parser as xlmp


def extract_token(corpus):
    """
    Extract tokens from a corpus
    """

    token_list = []

    for doc in corpus.get("document", []):
        article_id = doc.get("article", "").strip()
        title = doc.get("titre", "")
        text = doc.get("texte", "")

        words = re.findall(r"\b[a-zàâçéèêëîïôûùüÿñ-]+\b", f"{title} {text}".lower())

        for word in words:
            token_list.append((article_id, word))

    return token_list


def _generate_token_file(token_list):
    """
    Generate the corpus file
    """

    with open(C.TOKEN_FILE, "w", encoding="utf-8") as f:
        for t in token_list:
            article_id, word = t
            f.write(f"{article_id}\t{word}\n")


def _calcul_tf():
    """
    Calculate token frequencies
    """

    tf = swp.TermFrequencyBuilder().get_data()

    with open(C.TF_FILE, "w", encoding="utf-8") as f:
        for (doc_id, word), count in tf.items():
            f.write(f"{doc_id}\t{word}\t{count}\n")


def _generate_idf_score(corpus):
    """
    Generate a file that contains token and its idf
    """

    N = len(corpus["document"])
    df = swp.TokenFrequencyInOneDocument().get_data()
    sorted_df = dict(sorted(df.items(), key=lambda x: x[1], reverse=True))

    if not os.path.exists(C.OUTPUT_DIR):
        os.mkdir(C.OUTPUT_DIR)

    with open(C.IDF_FILE, "w", encoding="utf-8") as file:
        for token, freq in sorted_df.items():
            idf = math.log10(N / freq)
            file.write(token + "\t" + str(idf) + "\n")


def _generate_tfidf_scores():
    """
    Generate a file that contains token and its tfidf
    """

    idf = swp.IdfData().get_data()
    result = []

    with open(C.TF_FILE, "r", encoding="utf-8") as file:
        for line in file:
            document_id, token, tf = line.split("\t")
            tfidf = float(tf) * idf[token]

            result.append((document_id, token, tfidf))

    sorted_result = sorted(result, key=lambda x: x[2], reverse=False)

    with open(C.TFIDF_FILE, "w", encoding="utf-8") as output_file:
        for document_id, token, tfidf in sorted_result:
            output_file.write(document_id + "\t" + token + "\t" + str(tfidf) + "\n")


def segment():
    """
    Executes the complete text processing pipeline
    by tokenizing the corpus and sequentially
    calculating TF, IDF, and TF-IDF scores for indexing.
    """

    corpus = xlmp.get_corpus_data()

    _generate_token_file(extract_token(corpus))
    _calcul_tf()
    _generate_idf_score(corpus)
    _generate_tfidf_scores()
