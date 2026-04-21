import re

import common.constants.regex as R
import loader.tsv_parser as swp
import core.orthography.bigrams_generator as o_utils
from core.orthography import word_similarity


def _levenshtein_distance(s1: str, s2: str) -> int:
    """
    Calculates the Levenshtein distance between two strings.
    """

    len_1 = len(s1) + 1
    len_2 = len(s2) + 1
    dist: [[int]] = [[0] * len_2 for _ in range(len_1)]

    for i in range(len_1):
        dist[i][0] = i

    for i in range(len_2):
        dist[0][i] = i

    for i in range(1, len_1):
        for j in range(1, len_2):
            cost = 0 if s1[i - 1] == s2[j - 1] else 1

            deletion = dist[i - 1][j] + 1
            insertion = dist[i][j - 1] + 1
            substitution = dist[i - 1][j - 1] + cost

            dist[i][j] = min(deletion, insertion, substitution)

    return dist[len(s1)][len(s2)]


def _process_correction(
    lexicon: dict[str, str],
    candidates: [],
    final_result: [],
    raw_word: str,
):
    """
    Function, that correct the word by choosing one candidate between many.
    """

    if len(candidates) == 1:
        corrected_word, probability = candidates[0]

        print("Auto-correction (single candidate) :")
        print(f" - word : {raw_word}")
        print(f" - to stem : {corrected_word}")
        print(f" - probability : {probability * 100:.2f}%")

        final_result.append(corrected_word)

    elif len(candidates) > 1:
        dist, best_match = min(
            (_levenshtein_distance(raw_word, c), c) for c in candidates
        )
        word, probability = best_match

        print("Levenshtein decided the correction (multiple candidates) :")
        print(f" - best match : {word}")
        print(f" - Levenshtein distance : {dist}")
        print(f" - probability : {probability * 100:.2f}%")
        print(f" - with stem : {lexicon[word]}")

        final_result.append(lexicon[word])

    else:
        print("Unable to correct")
        final_result.append(f"[{raw_word}?]")


def process_query(
    stemmer,
    stop_words: [],
    proximity_threshold: float = 0.75,
    min_threshold: int = 3,
    max_threshold: int = 4,
) -> list[str]:
    """
    Analyzes and corrects the user query.
    """

    user_query = input("Please enter your search query: ")

    lexicon = swp.SnowballLemmaData().get_data()

    lexicon_bigrams: dict[str, set[str]] = o_utils.generate_bigrams_for_whole_lexicon(
        lexicon
    )

    print(f"--- Start analyzing query: '{user_query}' ---")

    final_result = []

    for raw_word in re.findall(R.EXTRACT_ALL, user_query):
        print()
        print(f"--> Processing term: '{raw_word}'")

        # Is specific entity
        if (
            re.match(r"^(\d{2})[/.-](\d{2})[/.-](\d{4})$", raw_word)
            or raw_word.isdigit()
        ):
            print("Keep intact")
            final_result.append(raw_word)
            continue

        # Is in our vocabulary
        if raw_word in lexicon.keys():
            print("Present in the vocabulary")
            final_result.append(stemmer.stem(raw_word))
            continue

        if raw_word in stop_words:
            print("Word not preserved, because it is in stop words")
            continue

        candidates: [] = word_similarity.process_prefix_search(
            lexicon_bigrams, raw_word, proximity_threshold, min_threshold, max_threshold
        )

        _process_correction(lexicon, candidates, final_result, raw_word)

    print(f"\nFinal corrected query: {' '.join(final_result)}")

    return final_result
