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
        "title_only": False,
        "operators": [],
        "key_words": [],
    }

    text_without_meta_data: str = rh.extract_metadata(structured_data, request)
    remaning_key_words: str = rh.extract_operators(
        structured_data, text_without_meta_data
    )
    stemmed_key_words: [str] = correction.process_query(
        stemmer, stop_words, remaning_key_words
    )

    structured_data["key_words"] = stemmed_key_words

    print(f"Request without meta data: {text_without_meta_data}")
    print(f"Remaning keyword: {remaning_key_words}")
    print(f"Stemmed query: {' '.join(stemmed_key_words)}")
    print("Structured data : ")
    pprint.pp(structured_data)
