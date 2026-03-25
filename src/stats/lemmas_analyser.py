import matplotlib.pyplot as plt

import common.constants as C


def _plot_lemma_execution_time(times):
    """
    Plot lemma execution time
    """

    plt.figure(figsize=(8, 5))
    method_labels_time = ["SpaCy (Lemmas)", "Snowball (Stems)"]
    plt.bar(method_labels_time, times, color=["red", "cyan"])
    plt.title("Execution Time Comparison (NLP)", fontsize=14)
    plt.ylabel("Time (seconds)", fontsize=12)
    for i, v in enumerate(times):
        plt.text(
            i, v + (max(times) * 0.01), f"{v:.2f} s", ha="center", fontweight="bold"
        )
    plt.tight_layout()
    plt.savefig(C.EXECUTION_TIME_BAR)
    plt.close()


def _plot_lemma_size(sizes):
    """
    Plot lemma size
    """

    plt.figure(figsize=(8, 5))
    method_labels_size = ["Original Words", "SpaCy (Lemmas)", "Snowball (Stems)"]
    plt.bar(method_labels_size, sizes, color=["pink", "red", "cyan"])
    plt.title("Vocabulary Size Comparison (Compression)", fontsize=14)
    plt.ylabel("Number of unique forms", fontsize=12)
    for i, v in enumerate(sizes):
        plt.text(i, v + (max(sizes) * 0.01), str(v), ha="center", fontweight="bold")
    plt.tight_layout()
    plt.savefig(C.VOCAB_COMPRESSION_FILE)
    plt.close()


def generate_lemma_statistics(times, sizes):
    """
    Generate bar charts for execution times and vocabulary sizes.
    """

    _plot_lemma_execution_time(times)
    _plot_lemma_size(sizes)
