import time
import tracemalloc

import spacy

import common.constants.file as F
from common.copus_extractor import extract_unique_words


def _create_lemme_with_spacy(token_list: [str]) -> (float, int, int):
    """
    Lemmatise words using SpaCy and save the original word with its lemma in a TSV file.
    """

    start_time = time.perf_counter()
    nlp = spacy.load("fr_core_news_sm")
    unique_lemmas = set()

    with open(F.SPACY_FILE, "w", encoding="utf8") as f:
        tracemalloc.start()
        doc = nlp(" ".join(token_list))

        for token in doc:
            if token.text.strip():
                unique_lemmas.add(token.lemma_)
                f.write(f"{token.text}\t{token.lemma_}\n")

        total_memory_use = tracemalloc.get_traced_memory()
        tracemalloc.stop()

    execution_time = time.perf_counter() - start_time

    return execution_time, len(unique_lemmas), total_memory_use


def _create_stem_with_snowball(token_list: [str], stemmer) -> (float, int, int):
    """
    Stem words using Snowball and save the original word with its stem in a TSV file,
    and also create an inverse table for reconstruction.
    """

    start_time = time.perf_counter()
    unique_stems = set()

    with open(F.SNOWBALL_FILE, "w", encoding="utf-8") as f:
        tracemalloc.start()

        for word in token_list:
            stem = stemmer.stem(word)
            unique_stems.add(stem)
            f.write(f"{word}\t{stem}\n")

        total_memory_use = tracemalloc.get_traced_memory()
        tracemalloc.stop()

    execution_time = time.perf_counter() - start_time

    return execution_time, len(unique_stems), total_memory_use


def lemmatise(stemmer) -> dict[str, any]:
    unique_token = extract_unique_words()

    spacy_exec_time, spacy_size, spacy_memory_use = _create_lemme_with_spacy(
        unique_token
    )
    snowball_exec_time, snowball_size, snowball_memory_use = _create_stem_with_snowball(
        unique_token, stemmer
    )

    return {
        "original_size": len(unique_token),
        "spacy": {
            "time": spacy_exec_time,
            "size": spacy_size,
            "memory": spacy_memory_use,
        },
        "snowball": {
            "time": snowball_exec_time,
            "size": snowball_size,
            "memory": snowball_memory_use,
        },
    }
