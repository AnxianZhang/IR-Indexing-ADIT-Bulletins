import xmltodict

import common.constants.file as F
from loader.file_reader import get_file_data


def get_corpus_data(corpus_file=F.CORPUS_FILE) -> dict[str, any]:
    """
    Parses the XML corpus file into a dictionary format
    and returns the core corpus content for processing.
    """

    corpus = get_file_data(corpus_file)
    return xmltodict.parse(corpus)["corpus"]
