import math
from collections import Counter


import common.constants as C
import loader.stop_word_parser as swp
from common.copus_extractor import extract_token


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


def segment(corpus):
    """
    Executes the complete text processing pipeline
    by tokenizing the corpus and sequentially
    calculating TF, IDF, and TF-IDF scores for indexing.
    """

    _generate_token_file(extract_token(corpus))
    _calcul_tf()
    _generate_idf_score(corpus)
    _generate_tfidf_scores()


def lemmatise_then_segment(corpus, stemmer):
    """
    Lemmatize, calculate TF, IDF, and TF-IDF, then save both IDF and TF-IDF files.
    """

    lemmatized_tokens = [
        (doc_id, stemmer.stem(word)) for doc_id, word in extract_token(corpus)
    ]
    lemmatized_tf = Counter(lemmatized_tokens)
    distinct_doc_lemma = set(lemmatized_tokens)
    lemmatized_df = Counter(lemma for _, lemma in distinct_doc_lemma)

    lemmatized_idf = {}
    for lemma, df_count in lemmatized_df.items():
        lemmatized_idf[lemma] = math.log10(len(corpus["document"]) / df_count)

    sorted_idf = sorted(lemmatized_idf.items(), key=lambda x: x[1])
    with open(C.LEMMAS_IDF_FILE, "w", encoding="utf-8") as f:
        f.writelines(f"{lemma}\t{score}\n" for lemma, score in sorted_idf)

    tfidf_results = []
    for (doc_id, lemma), tf in lemmatized_tf.items():
        score = tf * lemmatized_idf[lemma]
        tfidf_results.append((doc_id, lemma, score))

    tfidf_results.sort(key=lambda x: x[2])
    with open(C.LEMMAS_TFIDF_FILE, "w", encoding="utf-8") as f:
        f.writelines(
            f"{doc}\t{token}\t{score}\n" for doc, token, score in tfidf_results
        )
