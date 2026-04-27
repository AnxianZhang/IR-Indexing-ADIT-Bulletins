from collections import defaultdict

import common.constants.file as F


# pylint: disable=too-few-public-methods
# it is disabled, because we use template methode.
class TSVParser:
    def __init__(self, file_name):
        self.__file_name = file_name

    def _initialize_data(self):
        raise NotImplementedError(
            "Sub class of StopWordParser should implement initialize_data method"
        )

    def _process_row(self, data, item):
        raise NotImplementedError(
            "Sub class of StopWordParser should implement process_row method"
        )

    def get_data(self) -> dict[str, any]:
        """
        Generic algorithme to retrieve TSV data and then parse the data
        :return: parsed data
        """

        data = self._initialize_data()

        with open(self.__file_name, "r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()

                # skipping empty lines if exist
                if not line:
                    continue

                item = line.split("\t")
                self._process_row(data, item)

        return data


class TermFrequencyBuilder(TSVParser):
    """
    Calculate the frequency of each term for each document
    """

    def __init__(self):
        super().__init__(F.TOKEN_FILE)

    def _initialize_data(self):
        return defaultdict(int)

    def _process_row(self, data, item):
        if len(item) >= 2:
            doc_id = item[0]
            word = item[1]
            data[(doc_id, word)] += 1


class TokenFrequencyInOneDocument(TSVParser):
    """
    Constructs the number of documents in which the token t appears
    """

    def __init__(self):
        super().__init__(F.TF_FILE)

    def _initialize_data(self):
        return defaultdict(int)

    def _process_row(self, data, item):
        data[item[1]] += 1


class TokenFrequencyInAllDocuments(TokenFrequencyInOneDocument):
    """
    Calculate the total iteration of a token in all documents
    """

    def _process_row(self, data, item):
        if len(item) >= 3:
            data[item[1]] += int(item[2])


class IdfData(TSVParser):
    """
    Retrieve idf file data and put it into a dict
    """

    def __init__(self):
        super().__init__(F.IDF_FILE)

    def _initialize_data(self):
        return defaultdict(float)

    def _process_row(self, data, item):
        data[item[0]] = float(item[1])


class TfIdfData(TSVParser):
    """
    Retrieve tf-idf file data and put it into a dict
    """

    def _initialize_data(self):
        return defaultdict(float)

    def _process_row(self, data, item):
        data[(item[0], item[1])] = float(item[2])


class SnowballLemmaData(TSVParser):
    def __init__(self):
        super().__init__(F.SNOWBALL_FILE)

    def _initialize_data(self):
        return defaultdict(str)

    def _process_row(self, data, item):
        data[item[0]] = item[1]
