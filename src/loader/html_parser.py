import html
import re
from datetime import datetime

from loader import file_reader


def _is_identity_info(text: str) -> bool:
    """
    Filter out non-essential metadata and previously extracted contact info

    :param text: specific string to be checked
    :return: false if it is related to phone number, email or website
    """

    text = text.lower()
    if "tél" in text or "email" in text or "@" in text or "http" in text:
        return False

    return not sum(c.isdigit() for c in text) > 5


def _retrieve_person(line: str) -> dict[str, str]:
    """
    Retrieve the data of a person, if it exists
    """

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
        "nom": name,
        "organisation": organisation,
        "email": email,
        "telephone": phone_number,
        "site": website,
    }


def _retrieve_people(html_content: str) -> dict[str, [dict[str, str]]]:
    """
    Retrieves people data from html_content, it includes concat and author data

    :param html_content: .html row data
    :return: list of people data
    """

    # The first line that is retrieved is always contacts one
    # therefore the 2e one is systematically the author
    sections = {"contact": r"contacts?", "author": r"R(&eacute;|é)dacteur?"}

    results: dict[str, [dict[str, str]]] = {"author": [], "contact": []}

    for key, pattern in sections.items():
        block_match = re.search(
            pattern + r'.*?<p class="style44">.*?</p>',
            html_content,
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


def _retrieve_section_title(html_content: str) -> str or None:
    """
    Filter out the main title of a html file

    :param html_content: html row data
    :return: title of the main section
    """

    matcher = re.search(
        r'<span\s+class="style17">\s*([^<]+?)\s*</span>', html_content, re.IGNORECASE
    )

    if matcher:
        return html.unescape(matcher.group(1).strip())

    return None


def _retrieve_sections(html_content: str) -> str or None:
    """
    Retrieve file article from html_content.

    :param html_content: html row data
    :return:
    """

    matcher = re.search(
        r'<span\s+class="style42">\s*([^<]+?)\s*<br\s*/?>', html_content, re.IGNORECASE
    )

    if matcher:
        return html.unescape(matcher.group(1).strip())

    return None


def _retrieve_date(html_content: str) -> str or None:
    """
    Retrieve file date from html_content and convert it to a date object.
    The convertion is deliberate, because we think that it can be useful in the future

    :param html_content: html row data
    :return: datetime object or None
    """

    matcher = re.search(
        r"Origine :\s*.*?\(([\d/]+)\)", html_content, re.DOTALL | re.IGNORECASE
    )

    if matcher:
        date_str = matcher.group(1)

        try:
            if date_str == "1":
                print("oui")
            date_obj = datetime.strptime(date_str, "%d/%m/%Y")
            return date_obj.strftime("%d/%m/%Y")
        except ValueError:
            # In case the date format in the HTML varies
            return date_str

    return None


def _extract_images(html_content: str) -> [dict[str, str or None]]:
    """
    Extract all images in article if it exists

    :param html_content:
    :return: list of images
    """

    bouts = html_content.split("<img ")[1:]
    images_list: [dict[str, str or None]] = []
    for bout in bouts:
        src_match = re.search(r'src="([^"]+\.(?:jpg|jpeg))"', bout, re.IGNORECASE)
        if not src_match:
            continue

        url = src_match.group(1)

        if "drapeau" not in url.lower():
            raw_legend = bout.split("</div>")[0]
            raw_legend = re.sub(r"^[^>]*>", "", raw_legend)

            parsed_legend = re.sub(r"<[^>]+>", "|", raw_legend)
            parsed_legend = html.unescape(parsed_legend)
            parsed_legend = re.sub(r"\|+", "|", parsed_legend)
            parsed_legend = re.sub(r"\s*\|\s*", " | ", parsed_legend).strip(" |")

            images_list.append(
                {
                    "urlImage": url,
                    "legendeImage": parsed_legend if parsed_legend else None,
                }
            )

    return images_list


def _extract_article_number(html_content: str):
    """
    Extract article number from html content.

    :param html_content:
    :return: the number of the article
    """

    match = re.search(
        r"ADIT\s*:\s*</span>\s*<a[^>]*>\s*<span[^>]*>(\d+)",
        html_content,
        re.IGNORECASE | re.DOTALL,
    )

    if match:
        return match.group(1)

    return None


def _extract_bulletin_number(html_content: str):
    """
    Extract bulletin number from html content.

    :param html_content:
    :return: the number of bulletin
    """

    match = re.search(r"BE France[^\d]*(\d+)", html_content, re.IGNORECASE)

    if match:
        return match.group(1)
    return None


def _extract_text(html_content: str):
    """
    Extract text from html content

    :param html_content:
    :return: all text within the article
    """

    matcher = re.search(
        r'<p class="style93">.*?</p>\s*<p[^>]*>(.*?)</td>',
        html_content,
        re.DOTALL | re.IGNORECASE,
    )

    if matcher:
        raw_text = matcher.group(1)
        raw_text = re.sub(
            r"<div[^>]*>.*?</div>", " ", raw_text, flags=re.DOTALL | re.IGNORECASE
        )
        raw_text = re.sub(r"<br\s*/?>", " ", raw_text, flags=re.IGNORECASE)
        raw_text = re.sub(r"<[^>]+>", " ", raw_text)

        parsed_text = html.unescape(raw_text)
        parsed_text = re.sub(r"[ \t]+", " ", parsed_text)
        parsed_text = re.sub(r"\n\s*\n+", " ", parsed_text).strip()

        return parsed_text
    return None


def parse_all_file_raw_data() -> [dict[str, any]]:
    """
    Transform all needed data from htm file to a dictionary
    :return: parsed htm data
    """

    all_raw_data = file_reader.get_all_file_data()
    all_data: [dict[str, any]] = []

    for raw_data in all_raw_data:
        people_info = _retrieve_people(raw_data)

        all_data.append(
            {
                "contact": people_info["contact"],
                "auteur": people_info["author"][0]["nom"],
                "titre": _retrieve_section_title(raw_data),
                "rubrique": _retrieve_sections(raw_data),
                "date": _retrieve_date(raw_data),
                "images": _extract_images(raw_data),
                "article": _extract_article_number(raw_data),
                "bulletin": _extract_bulletin_number(raw_data),
                "texte": _extract_text(raw_data),
            }
        )

    return all_data
