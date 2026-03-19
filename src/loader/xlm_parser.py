import xmltodict

import common.constants as C
from loader.file_reader import get_file_data


def get_corpus_data(corpus_file=C.CORPUS_FILE):
    """
    Parses the XML corpus file into a dictionary format
    and returns the core corpus content for processing.
    """

    corpus = get_file_data(corpus_file)
    return xmltodict.parse(corpus)["corpus"]
