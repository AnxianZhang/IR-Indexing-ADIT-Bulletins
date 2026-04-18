import matplotlib.pyplot as plt

import common.constants.file as F


def _plot_2_bar_schema(labels, max_value, data, single_lambda_value, file_name):
    """
    Plot spacy and snowball stats
    """

    plt.bar(
        ["SpaCy (Lemmas)", "Snowball (Stems)"],
        data,
        alpha=0.7,
        color=["skyblue", "purple"],
    )
    plt.title(labels[0], fontsize=14)
    plt.ylabel(labels[1], fontsize=12)

    for i, v in enumerate(data):
        plt.text(
            i,
            v + max_value * 0.01,
            single_lambda_value(v, max_value),
            ha="center",
            fontweight="bold",
        )

    plt.tight_layout()
    plt.savefig(file_name)
    plt.close()


def _plot_lemma_compression_ratio(sizes):
    """
    Plot lemma compression ratio
    """

    default_corpus_len = max(sizes)
    filtered_sizes = [default_corpus_len - s for s in sizes if s != default_corpus_len]

    _plot_2_bar_schema(
        ["Vocabulary Size Compression", "Number of unique token"],
        default_corpus_len,
        filtered_sizes,
        lambda v, max_value: f"{v} ({(1 - (v / max_value) * 100):.2f}%)",
        F.VOCAB_COMPRESSION_FILE,
    )


def _plot_lemma_memory_usage(memory_usage):
    """
    Plot lemma memory usage
    """

    filtered_memory_usage = [m[1] / 10**6 for m in memory_usage]

    _plot_2_bar_schema(
        ["Vocabulary Size Memory", "Size (Mo)"],
        max(filtered_memory_usage),
        filtered_memory_usage,
        lambda v, max_value: f"{v:.2f}",
        F.VOCAB_MEMORY_FILE,
    )


def _plot_lemma_execution_time(times):
    """
    Plot lemma execution time
    """

    _plot_2_bar_schema(
        ["Execution Time Comparison (NLP)", "Time (seconds)"],
        max(times),
        times,
        lambda v, max_value: f"{v:.2f} s",
        F.EXECUTION_TIME_BAR,
    )


def _plot_lemma_size(sizes):
    """
    Plot lemma size, show the actual size,
    and its percentage against the default corpus size
    """
    default_corpus_len = max(sizes)

    plt.bar(
        ["Original Words", "SpaCy (Lemmas)", "Snowball (Stems)"],
        sizes,
        alpha=0.7,
        color=["pink", "skyblue", "purple"],
    )
    plt.title("Vocabulary size comparison", fontsize=14)
    plt.ylabel("Number of unique token", fontsize=12)

    for i, v in enumerate(sizes):
        # v + default_corpus_len * .01 : to put the text just above a bar
        plt.text(
            i,
            v + default_corpus_len * 0.01,
            f"{v} ({(v / default_corpus_len) * 100:.2f}%)",
            ha="center",
            fontweight="bold",
        )

    plt.tight_layout()
    plt.savefig(F.VOCAB_SIZE_FILE)
    plt.close()


def generate_lemma_statistics(stats_dict):
    """
    Generate bar charts for execution times and vocabulary sizes.
    """

    spacy_stats = stats_dict["spacy"]
    snowball_stats = stats_dict["snowball"]

    def get_values_from_stats(field_name):
        return [spacy_stats[field_name], snowball_stats[field_name]]

    _plot_lemma_execution_time(get_values_from_stats("time"))
    _plot_lemma_size([stats_dict["original_size"], *get_values_from_stats("size")])
    _plot_lemma_compression_ratio(
        [stats_dict["original_size"], *get_values_from_stats("size")]
    )
    _plot_lemma_memory_usage(get_values_from_stats("memory"))
