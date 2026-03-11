import xmltodict

import common.constants as C
from loader.file_reader import get_file_data


def get_corpus_data():
    corpus = get_file_data(C.CORPUS_FILE)
    return xmltodict.parse(corpus)["corpus"]
