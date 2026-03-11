from collections import defaultdict
import common.constants as C


def construct_document_frequency():
    """
    Constructs the number of documents in which the token t appears

    :return: dict with key as token and value as document frequency
    """

    # add 0 as default value
    df = defaultdict(int)

    with open(C.TF_FILE, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()

            # skipping empty lines if exist
            if not line:
                continue

            item = line.split("\t")
            df[item[1]] += 1

    return dict(df)


def get_idf_data():
    """
    Retrieve idf file data and put it into a dict

    :return: the corresponding idf dict
    """

    idf = defaultdict(float)

    with open(C.IDF_FILE, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()

            if not line:
                continue

            item = line.split("\t")
            idf[item[0]] = float(item[1])

    return idf
