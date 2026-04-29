import re


def _extract_explicit_keywords(text: str) -> tuple[[str], str]:
    """
    Extracts all keywords, that is succeeding the pattern "le mot"
    or "les mots"
    """

    # try to extract plural first
    plural_pattern = r"(?i)les mots\s+(\w+)\s+(\w+)"
    match_plural = re.search(plural_pattern, text)

    if match_plural:
        keywords = [m.rstrip("?.,!") for m in match_plural.groups() if m]
        cleaned_text = re.sub(plural_pattern, "", text).strip()
        return keywords, cleaned_text

    pattern = r"(?i)le mot\s+(\w+)"
    match = re.search(pattern, text)

    # then singular
    if match:
        key_word = match.group(1)
        text = re.sub(pattern, "", text).strip()
        return [key_word], text

    return [], text


def _extract_uppercase_starting_nouns(text: str) -> tuple[list[str], str]:
    """
    After explicit keywords' extraction, check if there is some
    upper case starting noun which keywords too
    """

    pattern = r"\b[A-Z][a-zA-Zà-öÀ-Ö]*\b"
    matches = re.findall(pattern, text)
    cleaned_text = re.sub(pattern, "", text).strip()

    return matches, cleaned_text


def _extract_keywords(text: str) -> tuple[str, str]:
    """
    Extract keywords that may be removed by the orthography correction.
    Possible causes :
        1. enable to correct
        2. don't exist in the corpus

    =====
    This function what first thought be extract data that don't exist in
    the corpus, but when we carefully think, it won't be usable later,
    because we will try so search somthing that don't exist ...
    =====
    """

    cleaned_text = extract_non_relevant_data(text)
    explicit_keywords, cleaned_text = _extract_explicit_keywords(cleaned_text)
    uppercase_nouns, cleaned_text = _extract_uppercase_starting_nouns(cleaned_text)

    return explicit_keywords + uppercase_nouns, cleaned_text


def extract_non_relevant_data(text: str) -> str:
    """
    Extracts irrelevant data from text, by deleting what is before pivot words
    after the extraction of metadata and logical operator

    :param text: remaning text after the boolean operator has been extracted
    """

    pattern = (
        r"(?i)^.*(?:(?:é|e)voqu(?:e|ent|ant)|(?:é|e)crits?|mots?|"
        r"articles?|traitant|poss(é|e)dant|provenant|contenant)\s+"
    )
    return re.sub(pattern, "", text).strip()
