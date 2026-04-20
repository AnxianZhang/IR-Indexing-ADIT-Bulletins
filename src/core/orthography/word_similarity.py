import core.orthography.bigrams_generator as o_utils


def _process_normal_prefix_score(_lex_word: str, _raw_word: str) -> float:
    """
    Calculate the common prefix score between the word and the lexicon.
    """

    i: int = 0
    while _raw_word[i] == _lex_word[i] and i < min(len(_lex_word), len(_raw_word)) - 1:
        i += 1

    return i / max(len(_lex_word), len(_raw_word))


def _bigrams_proximity_score(_query_bigrams: set[str], _lex_bigrams: set[str]) -> float:
    """
    Calculates similarity, by using bigrams distance.
    Return probability of similarity
    """

    intersection = _query_bigrams.intersection(_lex_bigrams)

    return (2.0 * len(intersection)) / (len(_query_bigrams) + len(_lex_bigrams))


def process_prefix_search(
    lexicon_bigrams: dict[str, set[str]],
    raw_word: str,
    proximity_threshold: float,
    min_threshold: int,
    max_threshold: int,
) -> [(str, str)]:
    """
    Return all candidates that are under proximity threshold
    """

    candidates: [(str, float)] = []

    for lex_word, lex_bigrams in lexicon_bigrams.items():
        if (
            len(lex_word) < min_threshold
            or len(raw_word) < min_threshold
            or abs(len(lex_word) - len(raw_word)) > max_threshold
        ):
            continue

        # Default way to calculate the proximity
        # current_lex_proximity: float = _process_normal_prefix_score(lex_word, raw_word)

        # New way to calculate the proximity
        current_lex_proximity: float = _bigrams_proximity_score(
            o_utils.generate_bigrams(raw_word), lex_bigrams
        )

        if current_lex_proximity >= proximity_threshold:
            candidates.append((lex_word, current_lex_proximity))

    return candidates
