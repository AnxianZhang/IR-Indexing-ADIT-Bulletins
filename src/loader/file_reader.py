import os


def get_file_data(file_name):
    """
    Get the whole provided file content.

    :return: data of the specified file
    """

    with open("BULLETINS/" + file_name, "r", encoding="utf-8") as file:
        return file.read()


def get_all_file_data():
    """
    Get the whole provided file content from all files within the specified directory.

    :return: list of all files data
    """

    data = []
    for file in os.listdir("BULLETINS"):
        if file.endswith(".htm"):
            data.append(get_file_data(file))
    return data
