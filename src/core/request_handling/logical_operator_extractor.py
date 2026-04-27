import re

# Operators that we've manually extracted from the corpus
LOGICAL_OPERATORS = {
    "NOT": ["mais pas", "sans", "ne parlent pas de", "non pas", "ne portent pas sur"],
    "OR": ["ou", "soit"],
    "AND": ["et", "impliquant", "liés à"],
}


def extract_operators(structured_data: dict[str, any], text: str) -> str:
    """
    Extracts operators from the remaining text without metadata
    """

    # list of a tuple (operator, operator type)
    all_ops: [(str, str)] = []
    found = []

    for op_type, ops in LOGICAL_OPERATORS.items():
        for op in ops:
            all_ops.append((op, op_type))

    all_ops.sort(key=lambda x: len(x[0]), reverse=True)

    for op, op_type in all_ops:
        pattern = r"(?i)\b" + re.escape(op) + r"\b"

        for match in re.finditer(pattern, text):
            found.append((match.start(), op_type))

    # Sort by the word position in the original text
    found.sort(key=lambda x: x[0])

    # Filter and clean the original text
    cleaned_text = text
    for op, _ in all_ops:
        pattern = r"(?i)\b" + re.escape(op) + r"\b"
        cleaned_text = re.sub(pattern, " ", cleaned_text)

    structured_data["operators"] = [op for _, op in found]

    return re.sub(r"\s+", " ", cleaned_text).strip()
