import re


def _extract_image_filter(text: str) -> tuple[str, any]:
    """
    Search if the segmented data contains 'image(s)' or not
    """

    has_image = None

    # Negative constraints
    if re.search(r"(?i)sans\s+image", text):
        has_image = False
        text = re.sub(r"(?i)sans\s+image", " ", text)

    elif re.search(r"(?i)(?:avec|contenant|ont)\s+(?:une\s+|des\s+)?images?", text):
        has_image = True
        text = re.sub(
            r"(?i)(?:avec|contenant|ont)\s+(?:une\s+|des\s+)?images?", " ", text
        )

    return text, has_image


def _extract_title_filter(text: str) -> tuple[str, bool]:
    """
    Search if the segmented data contains 'title' or not.
    """

    title_only = False

    pattern = (
        r"(?i)titre\s+(?:contient|évoque)"
        r"(?:\s+le\s+(?:mot|terme)(?:\s+de)?)?|dans\s+le\s+titre"
    )

    if re.search(pattern, text):
        title_only = True
        text = re.sub(pattern, " ", text)

    return text, title_only


def _extract_topics(text: str) -> tuple[str, [str]]:
    """
    Extracts topics from a segmented data
    """

    found_topics = []
    topic_patterns = {
        r"focus": "Focus",
        r"horizons?\s+enseignement": "Horizons Enseignement",
        r"en\s+direct\s+des\s+laboratoires": "En direct des laboratoires",
        r"actualités\s+innovations?": "Actualités Innovations",
        r"a\s+lire": "A lire",
        r"év[èé]nements?": "Evénement",
    }

    for pattern, name in topic_patterns.items():
        if re.search(pattern, text, re.IGNORECASE):
            found_topics.append(name)
            text = re.sub(pattern, " ", text, flags=re.IGNORECASE)

    text = re.sub(r"(?i)\brubriques?\b", " ", text)

    return text, found_topics


def _extract_temporal_constraints(text: str) -> tuple[str, any, any]:
    d_min, d_max = None, None
    months = (
        r"(?:janvier|février|mars|avril|mai|juin|"
        r"juillet|août|septembre|octobre|novembre|décembre)"
    )

    date_regex = (
        r"(\d{2}/\d{2}/\d{4}|(?:\d{1,2}(?:\s+er)?\s+)?"
        + months
        + r"(?:\s+\d{4})?|\d{4})"
    )

    # Ranged dates
    range_pattern = (
        r"(?i)entre\s+(?:le\s+)?" + date_regex + r"\s+et\s+(?:le\s+)?" + date_regex
    )
    range_match = re.search(range_pattern, text)

    if range_match:
        d_min, d_max = range_match.group(1), range_match.group(2)
        text = text.replace(range_match.group(0), " ")
        return text, d_min, d_max

    # Current and future dates
    after_pattern = r"(?i)(?:après|[àa]\s+partir\s+de)\s+(?:le\s+)?" + date_regex
    after_match = re.search(after_pattern, text)

    if after_match:
        d_min = after_match.group(1)
        text = text.replace(after_match.group(0), " ")

    # Fixed date, no range
    fixed_date_pattern = (
        r"(?i)(?:en|année|du|au\s+mois\s+de|"
        r"(?:dat[ée]s|datent)\s+du|publiés\s+en)\s+(?:le\s+)?" + date_regex
    )
    fixed_date_match = re.search(fixed_date_pattern, text)

    if fixed_date_match and not d_min:
        d_min = d_max = fixed_date_match.group(1)
        text = text.replace(fixed_date_match.group(0), " ")

    return text, d_min, d_max


def extract_metadata(query: str) -> tuple[dict[str, any], str]:
    """
    Metadata extraction, limited to TD corpus
    """

    metadata = {
        "topics": [],
        "date_min": None,
        "date_max": None,
        "has_image": None,
        "title_only": False,
        "excluded_keywords": [],
    }

    # Negative constraints
    exclusion_match = re.search(r"(?i)(?:mais\s+pas|non\s+pas)\s+(.*)", query)
    if exclusion_match:
        metadata["excluded_keywords"].append(exclusion_match.group(1).strip())
        query = query[: exclusion_match.start()]

    query, metadata["has_image"] = _extract_image_filter(query)
    query, metadata["title_only"] = _extract_title_filter(query)
    query, metadata["topics"] = _extract_topics(query)
    query, metadata["date_min"], metadata["date_max"] = _extract_temporal_constraints(
        query
    )

    return metadata, re.sub(r"\s+", " ", query).strip()
