import re

import common.constants.file as F
import loader.tsv_parser as swp
import loader.xlm_parser as xlmp
from core import corpus


def _build_stop_words(global_frequency, idf_file, threshold=0.60, min_count=2):
    """
    Build a set of stop words from idf file where it is lower
    than the threshold of min_count
    """

    stop_words = []

    with open(idf_file, "r", encoding="utf-8") as f:
        for line in f:
            word, freq = line.strip().split("\t")
            if float(freq) <= threshold or global_frequency[word] <= min_count:
                stop_words.append(word)

    return stop_words


def _substitute(text, stop_words):
    """
    Remove all word in the provided text that are not in stop_words
    """

    words = re.findall(r"\b[a-zA-Zàâçéèêëîïôûùüÿñ-]+\b", text)

    stop_words_set = set(stop_words)
    filtered_words = [w for w in words if w not in stop_words_set]

    return " ".join(filtered_words)


def _substitute_and_lemmatise(text, stop_words, stemmer):
    """
    Remove all word in the provided text that are not in stop_words
    """

    # Regex for French words (including accents and hyphens)
    words = re.findall(r"\b[a-zA-Zàâçéèêëîïôûùüÿñ-]+\b", text.lower())

    # We lemmatize first, then filter
    filtered_lemmas = []
    for w in words:
        lemma = stemmer.stem(w)
        if lemma and lemma not in stop_words:
            filtered_lemmas.append(lemma)

    return " ".join(filtered_lemmas)


def _process_corpus(input_idf_file, output_xml_file, processing_func):
    """
    Generic engine to filter and save a corpus.
    """

    global_freq = swp.TokenFrequencyInAllDocuments().get_data()
    stop_words = _build_stop_words(global_freq, input_idf_file)

    data = xlmp.get_corpus_data()
    documents = data.get("document", [])

    for doc in documents:
        doc["titre"] = processing_func(doc.get("titre", ""), stop_words)
        doc["texte"] = processing_func(doc.get("texte", ""), stop_words)

    corpus.build_xml_root(documents, output_xml_file)

    return stop_words


def generate_filtered_corpus():
    """
    Simple filtering, then return stop word.
    """

    return _process_corpus(F.IDF_FILE, F.FILTERED_CORPUS_FILE, _substitute)


def generate_final_lemmatized_corpus(stemmer):
    """
    Lemmatisation + Filtering, then return stop word.
    """

    return _process_corpus(
        F.LEMMAS_IDF_FILE,
        F.LEMMATISED_FILTERED_CORPUS_FILE,
        lambda text, sw: _substitute_and_lemmatise(text, sw, stemmer),
    )
