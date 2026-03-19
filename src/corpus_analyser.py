from collections import Counter

import matplotlib.pyplot as plt

import common.constants as C
import loader.stop_word_parser as swp
import loader.xlm_parser as xlmp
from segmenter import extract_token


def _handle_default_corpus():
    """
    Establishes the baseline Zipf distribution by calculating word
    frequencies and assigning a fixed rank to each token
    from the raw corpus.
    """

    data = swp.TokenFrequencyInAllDocuments().get_data()
    sorted_raw = sorted(data.items(), key=lambda x: x[1], reverse=True)

    dict_ranks = {}
    raw_frequencies = []
    raw_ranks = []

    for i, (word, freq) in enumerate(sorted_raw):
        rank = i + 1
        dict_ranks[word] = rank
        raw_ranks.append(rank)
        raw_frequencies.append(freq)

    return data, dict_ranks, raw_frequencies, raw_ranks


def _handle_filtered_corpus(dict_ranks):
    """
    Processes the filtered corpus to extract global term frequencies
    and aligns them with their original ranks
    from the baseline distribution.
    """

    filtered_tokens = extract_token(xlmp.get_corpus_data(C.FILTERED_CORPUS_FILE))
    filtered_counts = Counter([x[1] for x in filtered_tokens])

    filtered_ranks = []
    filtered_frequencies = []

    for word, freq in filtered_counts.items():
        if word in dict_ranks:
            filtered_ranks.append(dict_ranks[word])
            filtered_frequencies.append(freq)

    return filtered_ranks, filtered_frequencies, filtered_counts


def _handle_filtered_corpus_anomaly(data, filtered_counts, dict_ranks):
    """
    Identifies tokens with higher frequencies in the filtered corpus than the raw baseline
    typically resulting from improved regex-based tokenization.
    """

    f_ranks_anomalies = []
    f_freqs_anomalies = []
    for word, freq in filtered_counts.items():
        if word in dict_ranks:
            rank = dict_ranks[word]
            if freq > data.get(word, 0):
                f_ranks_anomalies.append(rank)
                f_freqs_anomalies.append(freq)

    return f_ranks_anomalies, f_freqs_anomalies


def _generate_corpus_zipf_mandelbrot_distribution():
    """
    Generates Zipf distribution plot comparing raw
    frequencies, filtered frequencies, and tokenization
    anomalies to visualize the impact of the filtering process.
    """
    data, dict_ranks, raw_frequencies, raw_ranks = _handle_default_corpus()
    filtered_ranks, filtered_frequencies, filtered_counts = _handle_filtered_corpus(
        dict_ranks
    )
    f_ranks_anomalies, f_freqs_anomalies = _handle_filtered_corpus_anomaly(
        data, filtered_counts, dict_ranks
    )

    plt.figure(figsize=(12, 7))

    plt.loglog(
        raw_ranks,
        raw_frequencies,
        ".",
        color="blue",
        alpha=0.2,
        label="Raw corpus frequency",
    )

    plt.loglog(
        filtered_ranks,
        filtered_frequencies,
        ".",
        color="red",
        alpha=0.8,
        label="Frequency after filtering",
    )

    plt.loglog(
        f_ranks_anomalies,
        f_freqs_anomalies,
        ".",
        color="lime",
        alpha=0.9,
        label="Anomalies",
    )

    plt.title("Superposition Zipf : comparison between filtered and unfiltered corpus")
    plt.xlabel("Rank (log)")
    plt.ylabel("Frequency (log)")
    plt.legend()
    plt.grid(True, which="both", ls="-", alpha=0.1)

    plt.savefig(C.ZIPF_DISTRIBUTION_FILE, dpi=300)


def generate_statistics():
    """
    Function use to generate any statistics.
    """

    _generate_corpus_zipf_mandelbrot_distribution()
