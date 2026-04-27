from collections import Counter

import matplotlib.pyplot as plt

import common.constants.file as F
import loader.tsv_parser as swp
import loader.xlm_parser as xlmp
from common.copus_extractor import extract_token


def _handle_default_corpus() -> (dict[str, any], dict[str, int], [float], [int]):
    """
    Establishes the baseline Zipf distribution by calculating word
    frequencies and assigning a fixed rank to each token
    from the raw corpus.
    """

    data = swp.TokenFrequencyInAllDocuments().get_data()
    sorted_raw = sorted(data.items(), key=lambda x: x[1], reverse=True)

    dict_ranks: dict[str, int] = {}
    raw_frequencies: [float] = []
    raw_ranks: [int] = []

    for i, (word, freq) in enumerate(sorted_raw):
        rank = i + 1
        dict_ranks[word] = rank
        raw_ranks.append(rank)
        raw_frequencies.append(freq)

    return data, dict_ranks, raw_frequencies, raw_ranks


def _handle_filtered_corpus(dict_ranks) -> ([int], [float], [float], Counter):
    """
    Processes the filtered corpus to extract global term frequencies
    and aligns them with their original ranks
    from the baseline distribution.
    """

    filtered_tokens: [int, str] = extract_token(
        xlmp.get_corpus_data(F.FILTERED_CORPUS_FILE)
    )
    filtered_counts = Counter([x[1] for x in filtered_tokens])

    filtered_ranks: [int] = []
    filtered_frequencies: [float] = []

    for word, freq in filtered_counts.items():
        if word in dict_ranks:
            filtered_ranks.append(dict_ranks[word])
            filtered_frequencies.append(freq)

    return filtered_ranks, filtered_frequencies, filtered_counts


def _handle_filtered_corpus_anomaly(
    data, filtered_counts, dict_ranks
) -> ([int], [float]):
    """
    Identifies tokens with higher frequencies in the filtered corpus than the raw baseline
    typically resulting from improved regex-based tokenization.
    """

    f_ranks_anomalies: [int] = []
    f_freqs_anomalies: [float] = []

    for word, freq in filtered_counts.items():
        if word in dict_ranks:
            rank = dict_ranks[word]
            if freq != data.get(word, 0):
                f_ranks_anomalies.append(rank)
                f_freqs_anomalies.append(freq)

    return f_ranks_anomalies, f_freqs_anomalies


def _save_individual_plot(rank_and_freq, color, label, filename, title):
    """
    save a single scatter plot.
    """

    ranks, freqs = rank_and_freq

    plt.figure(figsize=(12, 7))
    plt.loglog(ranks, freqs, ".", color=color, alpha=0.8, label=label)

    plt.xlim(1, 30000)
    plt.ylim(1, 30000)

    plt.title(title)
    plt.xlabel("Rank (log)")
    plt.ylabel("Frequency (log)")
    plt.legend()
    plt.grid(True, which="both", ls="-", alpha=0.1)
    plt.savefig(filename, dpi=300)
    plt.close()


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

    _save_individual_plot(
        (raw_ranks, raw_frequencies),
        "purple",
        "Raw corpus",
        F.ZIPF_RAW_DISTRIBUTION_FILE,
        "Zipf: Raw Corpus Only",
    )

    _save_individual_plot(
        (filtered_ranks, filtered_frequencies),
        "skyblue",
        "Filtered corpus",
        F.ZIPF_FILTERED_DISTRIBUTION_FILE,
        "Zipf: Filtered Corpus Only",
    )

    plt.figure(figsize=(12, 7))
    plt.loglog(
        raw_ranks,
        raw_frequencies,
        ".",
        color="purple",
        alpha=0.2,
        label="Raw corpus frequency",
    )
    plt.loglog(
        filtered_ranks,
        filtered_frequencies,
        ".",
        color="skyblue",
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

    plt.title("Superposition Zipf: Comparison between filtered and unfiltered corpus")
    plt.xlabel("Rank (log)")
    plt.ylabel("Frequency (log)")
    plt.legend()
    plt.grid(True, which="both", ls="-", alpha=0.1)
    plt.savefig(F.ZIPF_SUPERPOSED_DISTRIBUTION_FILE, dpi=300)
    plt.close()


def _plot_tfidf_distribution(scores, tfidf_plot_file, tfidf_hist_file):
    """
    Reads the TF-IDF file and plots the distribution of scores.
    Expected format: doc_id  word  score
    """

    if not scores:
        print("No scores greater than 0 found. Please check your IDF calculations.")
        return

    scores.sort(reverse=True)

    plt.figure(figsize=(10, 6))
    plt.plot(scores, color="purple", alpha=0.7)
    plt.title("TF-IDF Score Distribution (Word Significance)")
    plt.xlabel("Words (sorted by importance)")
    plt.ylabel("TF-IDF Score")
    plt.grid(True, alpha=0.3)
    plt.savefig(tfidf_plot_file, dpi=300)
    plt.close()

    plt.figure(figsize=(10, 6))
    plt.hist(scores, bins=50, color="skyblue", edgecolor="black")
    plt.title("Word Importance Distribution (Histogram)")
    plt.xlabel("TF-IDF Score")
    plt.ylabel("Number of Words")
    plt.savefig(tfidf_hist_file, dpi=300)
    plt.close()


def _plot_superposed_distribution(scores):
    for s in scores:
        s.sort(reverse=True)

    plt.figure(figsize=(10, 6))
    plt.hist(
        scores,
        bins=50,
        alpha=0.7,
        color=["skyblue", "purple"],
        label=["Default tfidf", "Stemmed tfidf"],
    )
    plt.title("TF-IDF Score Distribution Comparison")
    plt.xlabel("TF-IDF Score")
    plt.ylabel("Number of words")
    plt.legend()
    plt.savefig(F.TFIDF_COMPARISON, dpi=300)
    plt.close()


def generate_corpus_statistics():
    """
    Function use to generate corpus statistics.
    """

    _generate_corpus_zipf_mandelbrot_distribution()

    tfidf_data = swp.TfIdfData(F.TFIDF_FILE).get_data()
    default_scores = [score for score in tfidf_data.values() if score > 0]
    _plot_tfidf_distribution(default_scores, F.TFIDF_PLOT, F.TFIDF_HIST)

    lammatised_tfidf_data = swp.TfIdfData(F.LEMMAS_TFIDF_FILE).get_data()
    lammatised_scores = [score for score in lammatised_tfidf_data.values() if score > 0]
    _plot_tfidf_distribution(
        lammatised_scores, F.LEMMTISED_TFIDF_PLOT, F.LEMMTISED_TFIDF_HIST
    )

    _plot_superposed_distribution([default_scores, lammatised_scores])
