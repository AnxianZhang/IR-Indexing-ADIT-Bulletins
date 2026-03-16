import matplotlib.pyplot as plt
import numpy as np

import common.constants as C
import loader.stop_word_parser as swp


def generate_corpus_zipf_mandelbrot_distribution():
    data = swp.TokenFrequencyInAllDocuments().get_data()
    v = list(data.values())

    # sort frequency in descending order
    frequencies = np.sort(v)[::-1]
    ranks = np.arange(1, len(frequencies) + 1)

    plt.figure(figsize=(10, 6))

    # plot both axes on a logarithmic scale
    plt.loglog(
        ranks, frequencies, marker=".", linestyle="none", alpha=0.5, color="blue"
    )

    plt.title("Zipf distribution of all words in our Corpus")
    plt.xlabel("Rank (log)")
    plt.ylabel("Frequency (log)")
    plt.grid(True, which="both", ls="-", alpha=0.2)

    plt.savefig(C.ZIPF_DISTRIBUTION_FILE, dpi=300, bbox_inches="tight")
    plt.close()
