import os

import common.constants.directory as D


def get_file_data(path) -> str:
    """
    Get the whole provided file content.

    :return: data of the specified file
    """

    with open(path, "r", encoding="utf-8") as file:
        return file.read()


def get_corpus_out_xml_files() -> str:
    """
    Get the whole provided file content from the corpus.xml file.

    :return: content of the corpus
    """

    with open("out/" + "corpus.xml", "r", encoding="utf-8") as file:
        return file.read()


def get_all_file_data() -> [str]:
    """
    Get the whole provided file content from all files within the specified directory.

    :return: list of all files data
    """

    data = []
    for file in os.listdir(D.INPUT_DIR):
        if file.endswith(".htm"):
            data.append(get_file_data(D.INPUT_DIR + file))

    return data
