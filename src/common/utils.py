import os

import common.constants.directory as D


def create_all_needed_directories():
    """
    Create all directories that will be used by the program.
    """

    for folder in [
        D.OUTPUT_DIR,
        D.DATA_DIR,
        D.STATS_DIR,
        D.DIAGRAM_DIR,
        D.INVERTED_DIR,
    ]:
        os.makedirs(folder, exist_ok=True)
