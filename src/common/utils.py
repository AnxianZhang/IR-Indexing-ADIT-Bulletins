import os

import common.constants as C


def create_all_needed_directories():
    """
    Create all directories that will be used by the program.
    """

    for folder in [
        C.OUTPUT_DIR,
        C.DATA_DIR,
        C.STATS_DIR,
        C.DIAGRAM_DIR,
        C.INVERTED_DIR,
    ]:
        os.makedirs(folder, exist_ok=True)
