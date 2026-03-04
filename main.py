import os
import re
import zipfile
import xml.etree.ElementTree as ET

def extraire_numero_article(html_content):
    article_xml = ET.Element('article')
    
    match = re.search(r'ADIT\s*:\s*</span>\s*<a[^>]*>\s*<span[^>]*>(\d+)', html_content, re.IGNORECASE | re.DOTALL)
    
    if match:
        article_xml.text = match.group(1)
    else:
        article_xml.text = "Numéro article introuvable"
        
    return article_xml

dossier = "BULLETINS"
nom_zip = "resultats_articles.zip"

with zipfile.ZipFile(nom_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
    for nom_fichier in os.listdir(dossier):
        if nom_fichier.endswith(".htm"):
            chemin_htm = os.path.join(dossier, nom_fichier)
            nom_base = os.path.splitext(nom_fichier)[0]
            nom_xml = f"{nom_base}.xml"
            
            with open(chemin_htm, "r", encoding="utf-8", errors="ignore") as f:
                contenu_html = f.read()
            
            document_xml = ET.Element('document')
            article_xml = extraire_numero_article(contenu_html)
            document_xml.append(article_xml)
            
            if hasattr(ET, 'indent'):
                ET.indent(document_xml)
            
            xml_str = ET.tostring(document_xml, encoding="utf-8", xml_declaration=True)
            zipf.writestr(nom_xml, xml_str)