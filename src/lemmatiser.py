import time

import spacy

import common.constants as C
from common.copus_extractor import extract_unique_words


def _create_lemme_with_spacy(token_list):
    """
    Lemmatise words using SpaCy and save the original word with its lemma in a TSV file.
    """

    start_time = time.perf_counter()
    nlp = spacy.load("fr_core_news_sm")
    unique_lemmas = set()

    with open(C.SPACY_FILE, "w", encoding="utf8") as f:
        doc = nlp(" ".join(token_list))

        for token in doc:
            if token.text.strip():
                unique_lemmas.add(token.lemma_)
                f.write(f"{token.text}\t{token.lemma_}\n")

    execution_time = time.perf_counter() - start_time

    return execution_time, len(unique_lemmas)


def _create_stem_with_snowball(token_list, stemmer):
    """
    Stem words using Snowball and save the original word with its stem in a TSV file,
    and also create an inverse table for reconstruction.
    """

    start_time = time.perf_counter()
    unique_stems = set()

    with open(C.SNOWBALL_FILE, "w", encoding="utf-8") as f:
        for word in token_list:
            stem = stemmer.stem(word)
            unique_stems.add(stem)
            f.write(f"{word}\t{stem}\n")

    execution_time = time.perf_counter() - start_time

    return execution_time, len(unique_stems)


def lemmatise(stemmer):
    unique_token = extract_unique_words()

    original_size = len(unique_token)
    spacy_exec_time, spacy_size = _create_lemme_with_spacy(unique_token)
    snowball_exec_time, snowball_size = _create_stem_with_snowball(
        unique_token, stemmer
    )

    return original_size, spacy_exec_time, spacy_size, snowball_exec_time, snowball_size
