import re
import xml.etree.ElementTree as ET

import common.constants as C
import loader.stop_word_parser as swp
import loader.xlm_parser as xlmp
from loader.html_parser import parse_all_file_raw_data


def _build_stop_words(global_frequency, idf_file, threshold=0.55, min_count=2):
    """
    Build a set of stop words from idf file where it is lower
    than the threshold of min_count
    """

    stop_words = []

    with open(idf_file, "r", encoding="utf-8") as f:
        for line in f:
            word, freq = line.strip().split("\t")
            if float(freq) <= threshold or global_frequency[word] <= min_count:
                stop_words.append(word)

    return stop_words


def _substitute(text, stop_words):
    """
    Remove all word in the provided text that are not in stop_words
    """

    words = re.findall(r"\b[a-zA-Zàâçéèêëîïôûùüÿñ-]+\b", text)

    stop_words_set = set(stop_words)
    filtered_words = [w for w in words if w not in stop_words_set]

    return " ".join(filtered_words)


def _substitute_and_lemmatise(text, stop_words, stemmer):
    """
    Remove all word in the provided text that are not in stop_words
    """

    # Regex for French words (including accents and hyphens)
    words = re.findall(r"\b[a-zA-Zàâçéèêëîïôûùüÿñ-]+\b", text.lower())

    # We lemmatize first, then filter
    filtered_lemmas = []
    for w in words:
        lemma = stemmer.stem(w)
        if lemma and lemma not in stop_words:
            filtered_lemmas.append(lemma)

    return " ".join(filtered_lemmas)


def _create_xml_element(parent, tag, text):
    """
    Helper function for creating an XML element
    """

    elem = ET.SubElement(parent, tag)
    elem.text = str(text) if text is not None else ""
    return elem


def _handle_xml_images(parent, raw_images):
    """
    Normalizes and appends image elements to the XML document.
    """

    img_root = ET.SubElement(parent, "images")

    if raw_images is None:
        raw_images = []

    if isinstance(raw_images, list):
        processed = [i.get("image", i) for i in raw_images if i is not None]
    elif isinstance(raw_images, dict):
        sub = raw_images.get("image")
        if sub is None:
            processed = []
        else:
            processed = sub if isinstance(sub, list) else [sub]
    else:
        processed = []

    for img in processed:
        if isinstance(img, dict):
            i_elem = ET.SubElement(img_root, "image")
            _create_xml_element(i_elem, "urlImage", img.get("urlImage", ""))
            _create_xml_element(i_elem, "legendeImage", img.get("legendeImage", ""))


def _build_xml_root(data_list, file_name):
    """
    Constructs a structured XML corpus from a list of document dictionaries
    while normalizing inconsistent nested data structures like contacts and images.
    """
    root = ET.Element("corpus")

    for info in data_list:
        doc = ET.SubElement(root, "document")

        # Champs simples
        fields = ["article", "bulletin", "date", "rubrique", "titre", "texte", "auteur"]
        for field in fields:
            _create_xml_element(doc, field, info.get(field, ""))

        # Extraction des logiques complexes
        _handle_xml_contacts(doc, info.get("contact", []))
        _handle_xml_images(doc, info.get("images", []))

    tree = ET.ElementTree(root)
    ET.indent(tree)
    tree.write(file_name, encoding="utf-8", xml_declaration=True)


def _handle_xml_contacts(parent, contacts):
    """Normalizes and appends contact elements to the XML document."""
    if isinstance(contacts, dict):
        contacts = [contacts]
    for c in contacts:
        c_elem = ET.SubElement(parent, "contact")
        for field in ["nom", "organisation", "email", "telephone", "site"]:
            _create_xml_element(c_elem, field, c.get(field, ""))


def create_corpus():
    """
    Create the corpus XML file
    """
    parsed_file_data = parse_all_file_raw_data()

    _build_xml_root(parsed_file_data, C.CORPUS_FILE)


def _process_corpus(input_idf_file, output_xml_file, processing_func):
    """
    Generic engine to filter and save a corpus.
    """

    global_freq = swp.TokenFrequencyInAllDocuments().get_data()
    stop_words = _build_stop_words(global_freq, input_idf_file)

    corpus = xlmp.get_corpus_data()
    documents = corpus.get("document", [])

    for doc in documents:
        doc["titre"] = processing_func(doc.get("titre", ""), stop_words)
        doc["texte"] = processing_func(doc.get("texte", ""), stop_words)

    _build_xml_root(documents, output_xml_file)


def generate_filtered_corpus():
    """
    Simple filtering.
    """
    _process_corpus(C.IDF_FILE, C.FILTERED_CORPUS_FILE, _substitute)


def generate_final_lemmatized_corpus(stemmer):
    """
    Lemmatisation + Filtering.
    """

    _process_corpus(
        C.LEMMAS_IDF_FILE,
        C.LEMMATISED_FILTERED_CORPUS_FILE,
        lambda text, sw: _substitute_and_lemmatise(text, sw, stemmer),
    )
