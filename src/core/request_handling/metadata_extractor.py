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


def _extract_title_filter(text: str, pattern: str) -> tuple[str, bool]:
    """
    Search if the segmented data contains 'title' or not.
    """

    title_only = False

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
    """
    Extract any data about dates, it takes in consideration :
        - single year
        - DD/MM/YYYY format
        - day (number) + month (word) + year (number
    If there is an interval, it takes it and split it in date_min & data_max
    """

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
        r"(?i)(?:en|année|de|du|(?:au|du)?\s*mois\s+de|"
        r"(?:dat[ée]s|datent)\s+du|publiés\s+en)\s+(?:le\s+)?" + date_regex
    )
    fixed_date_match = re.search(fixed_date_pattern, text)

    if fixed_date_match and not d_min:
        d_min = d_max = fixed_date_match.group(1)
        text = text.replace(fixed_date_match.group(0), " ")

    return text, d_min, d_max


def extract_metadata(structured_data: dict[str, any], query: str) -> str:
    """
    Metadata extraction, limited to TD corpus
    """

    query, structured_data["has_image"] = _extract_image_filter(query)
    query, structured_data["has_title"] = _extract_title_filter(
        query,
        (
            r"(?i)titre\s+(?:contient|évoque)"
            r"(?:\s+le\s+(?:mot|terme)(?:\s+de)?)?|dans\s+le\s+titre"
        ),
    )
    query, structured_data["has_bulletin"] = _extract_title_filter(
        query, r"(?i)bulletins?"
    )
    query, structured_data["topics"] = _extract_topics(query)
    query, structured_data["date_min"], structured_data["date_max"] = (
        _extract_temporal_constraints(query)
    )

    return re.sub(r"\s+", " ", query).strip()
