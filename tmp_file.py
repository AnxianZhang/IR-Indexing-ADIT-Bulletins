import re
import html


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
