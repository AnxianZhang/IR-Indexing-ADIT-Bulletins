import re
import html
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

with open("BULLETINS/68280.htm", "r", encoding="utf-8", errors="ignore") as f:
    contenu_html = f.read()

resultat_xml = extraire_images(contenu_html)

arbre = ET.ElementTree(resultat_xml)

if hasattr(ET, 'indent'):
    ET.indent(arbre) 

arbre.write("resultat.xml", encoding="utf-8", xml_declaration=True)