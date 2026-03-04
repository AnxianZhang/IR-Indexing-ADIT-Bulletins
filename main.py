import os
import re
import html
import zipfile
import xml.etree.ElementTree as ET

def extraire_texte(html_content):
    texte_xml = ET.Element('texte')
    
    texte_match = re.search(r'<p class="style93">.*?</p>\s*<p[^>]*>(.*?)</td>', html_content, re.DOTALL | re.IGNORECASE)
    
    if texte_match:
        texte_brut = texte_match.group(1)
        texte_brut = re.sub(r'<div[^>]*>.*?</div>', ' ', texte_brut, flags=re.DOTALL | re.IGNORECASE)
        texte_brut = re.sub(r'<br\s*/?>', '\n', texte_brut, flags=re.IGNORECASE)
        texte_brut = re.sub(r'<[^>]+>', ' ', texte_brut)
        
        texte_net = html.unescape(texte_brut)
        texte_net = re.sub(r'[ \t]+', ' ', texte_net)
        texte_net = re.sub(r'\n\s*\n+', '\n\n', texte_net).strip()
        
        texte_xml.text = texte_net
    else:
        texte_xml.text = "Texte introuvable"
        
    return texte_xml

dossier = "BULLETINS"
nom_zip = "resultats_textes.zip"

with zipfile.ZipFile(nom_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
    for nom_fichier in os.listdir(dossier):
        if nom_fichier.endswith(".htm"):
            chemin_htm = os.path.join(dossier, nom_fichier)
            nom_base = os.path.splitext(nom_fichier)[0]
            nom_xml = f"{nom_base}.xml"
            
            with open(chemin_htm, "r", encoding="utf-8", errors="ignore") as f:
                contenu_html = f.read()
            
            document_xml = ET.Element('document')
            texte_xml = extraire_texte(contenu_html)
            document_xml.append(texte_xml)
            
            if hasattr(ET, 'indent'):
                ET.indent(document_xml)
            
            xml_str = ET.tostring(document_xml, encoding="utf-8", xml_declaration=True)
            zipf.writestr(nom_xml, xml_str)