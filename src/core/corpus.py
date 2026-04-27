import xml.etree.ElementTree as ET
from xml.etree.ElementTree import Element

import common.constants.file as F
from loader.html_parser import parse_all_file_raw_data


def _create_xml_element(parent: Element, tag: str, text: str) -> Element:
    """
    Helper function for creating an XML element
    """

    elem = ET.SubElement(parent, tag)
    elem.text = str(text) if text is not None else ""

    return elem


def _handle_xml_images(parent: Element, raw_images: []):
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


def _handle_xml_contacts(parent: Element, contacts: dict):
    """Normalizes and appends contact elements to the XML document."""
    if isinstance(contacts, dict):
        contacts = [contacts]
    for c in contacts:
        c_elem = ET.SubElement(parent, "contact")
        for field in ["nom", "organisation", "email", "telephone", "site"]:
            _create_xml_element(c_elem, field, c.get(field, ""))


def build_xml_root(data_list: [dict[str, any]], file_name: str):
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


def create_corpus():
    """
    Create the corpus XML file
    """
    parsed_file_data = parse_all_file_raw_data()

    build_xml_root(parsed_file_data, F.CORPUS_FILE)
