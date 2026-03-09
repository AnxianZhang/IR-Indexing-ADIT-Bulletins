import re
from datetime import datetime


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
