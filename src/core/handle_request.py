import pprint

import core.request_handling as rh
from core.orthography import correction


def handle_request(stemmer, stop_words: [], request: str):
    """
    Handle the request provided by the user, it will:
        1. extracts all metadata
        2. extracts all logical keywords
        3. correct the remaining words

    For each step, the extracted data are stored in a dict
    """

    structured_data = {
        "topics": [],
        "date_min": None,
        "date_max": None,
        "has_image": None,
        "has_title": False,
        "has_bulletin": False,
        "operators": [],
        "key_words": [],
    }

    text_without_meta_data: str = rh.extract_metadata(structured_data, request)
    remaning_words_without_operators: str = rh.extract_operators(
        structured_data, text_without_meta_data
    )
    remaning_words = rh.extract_non_relevant_data(remaning_words_without_operators)
    remaning_key_words: [str] = correction.process_query(
        stemmer, stop_words, remaning_words
    )

    key_words: [str] = remaning_key_words

    structured_data["key_words"] = key_words

    print(f"Request without meta data: {text_without_meta_data}")
    print(f"Remaning words without operators: {remaning_words_without_operators}")
    print(f"Words without non relevant data: {remaning_words}")
    print(f"Key words: {key_words}")
    print(f"Stemmed query: {' '.join(remaning_key_words)}")
    print("Structured data : ")
    pprint.pp(structured_data)
