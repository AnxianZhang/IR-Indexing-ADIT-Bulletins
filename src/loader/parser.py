import html
import re
from datetime import datetime

from loader import file_reader


def _is_identity_info(text):
    """
    Filter out non-essential metadata and previously extracted contact info

    :param text: specific string to be checked
    :return: false if it is related to phone number, email or website
    """

    text = text.lower()
    if "tél" in text or "email" in text or "@" in text or "http" in text:
        return False

    if sum(c.isdigit() for c in text) > 5:
        return False
    return True


def _retrieve_person(line):
    # email
    email_match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", line)
    email = email_match.group(0) if email_match else ""

    # phone number
    phone_number_match = re.search(r"(\+33\s?\(0\)?\s?[1-9](?:[\s.-]?\d{2}){4})", line)
    phone_number = phone_number_match.group(1) if phone_number_match else ""

    # website
    url_match = re.search(r'https?://[^\s<>"]+', line)
    website = url_match.group(0) if url_match else ""

    parts = [p.strip() for p in "".join(line.split(" : ")[:1]).split(" - ")]
    cleaned_parts = [p for p in parts if _is_identity_info(p)]

    organisation = ""
    name = ""

    if len(cleaned_parts) == 1:
        organisation = cleaned_parts[0]
    else:
        # concat the split organisation name
        organisation = " ".join(cleaned_parts[: len(cleaned_parts) - 1])

    if len(cleaned_parts) > 1 and "http" not in cleaned_parts[len(cleaned_parts) - 1]:
        name = cleaned_parts[len(cleaned_parts) - 1]

    return {
        "name": name,
        "organisation": organisation,
        "email": email,
        "phone": phone_number,
        "website": website,
    }


def _retrieve_people(file_data):
    """
    Retrieves people data from file_data, it includes concat and author data

    :param file_data: .html row data
    :return: list of people data
    """

    # The first line that is retrieved is always contacts one
    # therefore the 2e one is systematically the author
    sections = {"contact": r"contacts?", "author": r"R(&eacute;|é)dacteur?"}

    results = {"author": [], "contact": []}

    for key, pattern in sections.items():
        block_match = re.search(
            pattern + r'.*?<p class="style44">.*?</p>',
            file_data,
            re.DOTALL | re.IGNORECASE,
        )

        if block_match:
            p_match = re.search(
                r'<p class="style44">.*?</p>', block_match.group(), re.DOTALL
            )

            if not p_match:
                continue

            p_block = html.unescape(p_match.group())

            # Normalizes the extracted HTML block by standardizing
            # separators (replacing whitespace gaps with ' - ') and stripping
            # all HTML tags for easier parsing.
            text_only = re.sub(r"\s*:\s*<br\s*/?>\s*-", " - ", p_block)
            text_only = re.sub(r"<br\s*/?>\s*-", " - ", text_only)
            text_only = re.sub(r"<br\s*/?>", "\n", text_only)
            text_only = re.sub(r"<.*?>-", "", text_only).strip()
            text_only = re.sub(r"<.*?>", "", text_only).strip()

            for line in text_only.split("\n"):
                results[key].append(_retrieve_person(line))

    return results


def _retrieve_section_title(file_data):
    """
    Filter out the main title of a html file

    :param file_data: html row data
    :return: title of the main section
    """

    matcher = re.search(
        r'<span\s+class="style17">\s*([^<]+?)\s*</span>', file_data, re.IGNORECASE
    )

    if matcher:
        return html.unescape(matcher.group(1).strip())

    return None


def _retrieve_sections(file_data):
    """
    Retrieve file article from file_data.

    :param file_data: html row data
    :return:
    """

    matcher = re.search(
        r'<span\s+class="style42">\s*([^<]+?)\s*<br\s*/?>', file_data, re.IGNORECASE
    )

    if matcher:
        return html.unescape(matcher.group(1).strip())

    return None


def _retrieve_date(file_data):
    """
    Retrieve file date from file_data and convert it to a date object.
    The convertion is deliberate, because we think that it can be useful in the future

    :param file_data: html row data
    :return: datetime object or None
    """

    matcher = re.search(
        r"Origine\s*.*?\(([\d/]+)\)", file_data, re.DOTALL | re.IGNORECASE
    )

    if matcher:
        date_str = matcher.group(1)

        try:
            date_obj = datetime.strptime(date_str, "%d/%m/%Y")
            return date_obj.strftime("%d/%m/%Y")
        except ValueError:
            # In case the date format in the HTML varies
            return date_str

    return None


def _extraire_images(html_content):
    bouts = html_content.split('<img ')[1:] 
    liste_images = []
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
            
            liste_images.append({
                "url": url,
                "legende": legende_nette if legende_nette else None
            })

    return liste_images


def _extraire_numero_article(html_content):
    
    match = re.search(r'ADIT\s*:\s*</span>\s*<a[^>]*>\s*<span[^>]*>(\d+)', html_content, re.IGNORECASE | re.DOTALL)
    
    if match:
        return match.group(1)
    
    return None
        
def _extraire_numero_bulletin(html_content):    
    match = re.search(r'BE France[^\d]*(\d+)', html_content, re.IGNORECASE)
    
    if match:
        return match.group(1)
    return None
def _extraire_texte(html_content):
    
    texte_match = re.search(r'<p class="style93">.*?</p>\s*<p[^>]*>(.*?)</td>', html_content, re.DOTALL | re.IGNORECASE)
    
    if texte_match:
        texte_brut = texte_match.group(1)
        texte_brut = re.sub(r'<div[^>]*>.*?</div>', ' ', texte_brut, flags=re.DOTALL | re.IGNORECASE)
        texte_brut = re.sub(r'<br\s*/?>', ' ', texte_brut, flags=re.IGNORECASE)
        texte_brut = re.sub(r'<[^>]+>', ' ', texte_brut)
        
        texte_net = html.unescape(texte_brut)
        texte_net = re.sub(r'[ \t]+', ' ', texte_net)
        texte_net = re.sub(r'\n\s*\n+', ' ', texte_net).strip()
        
        return texte_net
    return None
        
def parse_all_file_raw_data():
    """
    Transform all needed data from htm file to a dictionary
    :return: parsed htm data
    """

    all_raw_data = file_reader.get_all_file_data()
    all_data = []

    for raw_data in all_raw_data:
        people_info = _retrieve_people(raw_data)

        all_data.append(
            {
                "contact": people_info["contact"],
                "author": people_info["author"],
                "title": _retrieve_section_title(raw_data),
                "section": _retrieve_sections(raw_data),
                "date": _retrieve_date(raw_data),
                "images": _extraire_images(raw_data),
                "article": _extraire_numero_article(raw_data),
                "bulletin": _extraire_numero_bulletin(raw_data),
                "texte": _extraire_texte(raw_data),
            }
        )

    return all_data
