import os
import re
import html
import zipfile
import xml.etree.ElementTree as ET

def extraire_images(html_content):
    images_xml = ET.Element('images')
    bouts = html_content.split('<img ')[1:] 
    
    for bout in bouts:
        src_match = re.search(r'src="([^"]+\.(?:jpg|jpeg))"', bout, re.IGNORECASE)
        if not src_match:
            continue
            
        url = src_match.group(1)
        
        if 'drapeau' not in url.lower():
            legende_brute = bout.split('</div>')[0]
            legende_brute = re.sub(r'^[^>]*>', '', legende_brute)
            
            legende_nette = re.sub(r'<[^>]+>', '|', legende_brute)
            legende_nette = html.unescape(legende_nette)
            legende_nette = re.sub(r'\|+', '|', legende_nette)
            legende_nette = re.sub(r'\s*\|\s*', ' | ', legende_nette).strip(' |')
            
            image_xml = ET.SubElement(images_xml, 'image')
            url_xml = ET.SubElement(image_xml, 'urlImage')
            url_xml.text = url
            legende_xml = ET.SubElement(image_xml, 'legendeImage')
            legende_xml.text = legende_nette if legende_nette else "Aucune légende"

    return images_xml
def extraire_numero_article(html_content):
    article_xml = ET.Element('article')
    
    match = re.search(r'ADIT\s*:\s*</span>\s*<a[^>]*>\s*<span[^>]*>(\d+)', html_content, re.IGNORECASE | re.DOTALL)
    
    if match:
        article_xml.text = match.group(1)
    else:
        article_xml.text = "Numéro article introuvable"
        
    return article_xml
dossier = "BULLETINS"
nom_zip = "resultats_xml.zip"

with zipfile.ZipFile(nom_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
    for nom_fichier in os.listdir(dossier):
        if nom_fichier.endswith(".htm"):
            chemin_htm = os.path.join(dossier, nom_fichier)
            nom_base = os.path.splitext(nom_fichier)[0]
            nom_xml = f"{nom_base}.xml"
            
            with open(chemin_htm, "r", encoding="utf-8", errors="ignore") as f:
                contenu_html = f.read()
            
            resultat_xml = extraire_images(contenu_html)
            
            if len(resultat_xml) > 0:
                if hasattr(ET, 'indent'):
                    ET.indent(resultat_xml)
                
                xml_str = ET.tostring(resultat_xml, encoding="utf-8", xml_declaration=True)
                zipf.writestr(nom_xml, xml_str)
