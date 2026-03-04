import os
import re
import zipfile
import xml.etree.ElementTree as ET

def extraire_numero_bulletin(html_content):
    bulletin_xml = ET.Element('bulletin')
    
    match = re.search(r'BE France[^\d]*(\d+)', html_content, re.IGNORECASE)
    
    if match:
        bulletin_xml.text = match.group(1)
    else:
        bulletin_xml.text = "Numéro bulletin introuvable"
        
    return bulletin_xml

dossier = "BULLETINS"
nom_zip = "resultats_bulletins.zip"

with zipfile.ZipFile(nom_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
    for nom_fichier in os.listdir(dossier):
        if nom_fichier.endswith(".htm"):
            chemin_htm = os.path.join(dossier, nom_fichier)
            nom_base = os.path.splitext(nom_fichier)[0]
            nom_xml = f"{nom_base}.xml"
            
            with open(chemin_htm, "r", encoding="utf-8", errors="ignore") as f:
                contenu_html = f.read()
            
            document_xml = ET.Element('document')
            bulletin_xml = extraire_numero_bulletin(contenu_html)
            document_xml.append(bulletin_xml)
            
            if hasattr(ET, 'indent'):
                ET.indent(document_xml)
            
            xml_str = ET.tostring(document_xml, encoding="utf-8", xml_declaration=True)
            zipf.writestr(nom_xml, xml_str)