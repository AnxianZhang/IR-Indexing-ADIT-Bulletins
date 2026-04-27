from collections import defaultdict

import common.constants.file as F
import loader.xlm_parser as xmlp


def _create_inverted_index_for_common_tag(
    lemma_corpus_data: dict[str, any], tag: str, output_file_name: str
):
    """
    Create an inverted index for a tag
    """

    inverted_index = defaultdict(set)

    for doc in lemma_corpus_data:
        content = doc.get(tag, "")
        words = content.split() if isinstance(content, str) else content

        if words is not None:
            for word in words:
                inverted_index[word].add(doc.get("article"))

    with open(output_file_name, "w", encoding="utf-8") as f:
        for word, articles in inverted_index.items():
            f.write(f"{word}\t{' '.join(articles)}\t{len(articles)}\n")


def create_all_inverted_index():
    """
    Create an inverted index for each important category
    """

    lemma_corpus_data: dict[str, any] = xmlp.get_corpus_data(
        F.LEMMATISED_FILTERED_CORPUS_FILE
    )["document"]

    important_xml_tags = [
        ("titre", F.TITLE_II_FILE),
        ("texte", F.TEXT_II_FILE),
        ("date", F.DATE_II_FILE),
        ("auteur", F.AUTHOR_II_FILE),
        ("rubrique", F.SECTION_II_FILE),
    ]

    for tag, file_name in important_xml_tags:
        _create_inverted_index_for_common_tag(lemma_corpus_data, tag, file_name)
