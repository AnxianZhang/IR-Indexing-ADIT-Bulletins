import os
import xml.etree.ElementTree as ET

import common.constants as C


def create_corpus(article_data_list):
    """
    Create the corpus XML file, the default output fil is 'corpus.xml'

    :param article_data_list: the list of html data that have been parsed
    """

    root = ET.Element("corpus")

    for article_info in article_data_list:
        doc = ET.SubElement(root, "document")

        ET.SubElement(doc, "article").text = article_info.get("article", "")
        ET.SubElement(doc, "bulletin").text = article_info.get("bulletin", "")
        ET.SubElement(doc, "date").text = str(article_info.get("date", ""))
        ET.SubElement(doc, "rubrique").text = article_info.get("section", "")
        ET.SubElement(doc, "titre").text = article_info.get("title", "")
        ET.SubElement(doc, "texte").text = article_info.get("text", "")

        # AUTEURS
        ET.SubElement(doc, "auteur").text = article_info.get("author", [])[0].get(
            "name", ""
        )

        # CONTACTS
        for contact in article_info.get("contact", []):
            contact_elem = ET.SubElement(doc, "contact")
            ET.SubElement(contact_elem, "nom").text = contact.get("name", "")
            ET.SubElement(contact_elem, "organisation").text = contact.get(
                "organisation", ""
            )
            ET.SubElement(contact_elem, "email").text = contact.get("email", "")
            ET.SubElement(contact_elem, "telephone").text = contact.get("phone", "")
            ET.SubElement(contact_elem, "site").text = contact.get("website", "")

        # IMG
        images_elem = ET.SubElement(doc, "images")
        for img in article_info.get("images", []):
            img_elem = ET.SubElement(images_elem, "image")
            ET.SubElement(img_elem, "urlImage").text = img.get("url", "")
            ET.SubElement(img_elem, "legendeImage").text = img.get("legende", "")

    tree = ET.ElementTree(root)
    ET.indent(tree)

    if not os.path.exists(C.OUTPUT_DIR):
        os.mkdir(C.OUTPUT_DIR)

    tree.write(C.CORPUS_FILE, encoding="utf-8", xml_declaration=True)
