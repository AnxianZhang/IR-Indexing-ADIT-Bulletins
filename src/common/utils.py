import os

import common.constants as C


def create_all_needed_directories():
    """
    Create all directories that will be used by the program.
    """

    if not os.path.exists(C.OUTPUT_DIR):
        os.mkdir(C.OUTPUT_DIR)

    if not os.path.exists(C.STATISTICS_DIR):
        os.mkdir(C.STATISTICS_DIR)

    if not os.path.exists(C.DIAGRAM_DIR):
        os.mkdir(C.DIAGRAM_DIR)
