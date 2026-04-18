def generate_bigrams(word: str) -> set[str]:
    """
    Generates 2-character sequences.
    """

    return {word[i : i + 2] for i in range(len(word) - 1)} | {word[0], word[-1]}


def generate_bigrams_for_whole_lexicon(lexicon: dict[str, str]) -> dict[str, set[str]]:
    """
    Generates bigrams for a whole lexicon.
    """

    return {word: generate_bigrams(word) for word in lexicon}
