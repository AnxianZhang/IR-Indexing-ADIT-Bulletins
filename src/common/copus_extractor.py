import re

import common.constants.file as F
import common.constants.regex as R
import loader.xlm_parser as xlmp


def extract_token(corpus) -> [int, str]:
    """
    Extract tokens from a corpus
    """

    token_list: [int, str] = []

    for doc in corpus.get("document", []):
        article_id = doc.get("article", "").strip()
        title = doc.get("titre", "")
        text = doc.get("texte", "")

        words = re.findall(R.EXTRACT_ALL, f"{title} {text}")

        for word in words:
            token_list.append((article_id, word))

    return token_list


def extract_unique_words() -> [str]:
    token_list = extract_token(xlmp.get_corpus_data(F.FILTERED_CORPUS_FILE))
    unique_token: [str] = []

    for _, word in token_list:
        if word not in unique_token:
            unique_token.append(word)

    return unique_token
