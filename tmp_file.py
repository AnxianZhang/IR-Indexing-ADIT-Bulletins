import re
import html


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
