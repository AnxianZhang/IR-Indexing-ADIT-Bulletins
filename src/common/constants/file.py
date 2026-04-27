import common.constants.directory as D
import common.constants.extention as E

# --- Corpus Files (Data) ---
CORPUS_FILE = D.DATA_DIR + "corpus_full.xml"
FILTERED_CORPUS_FILE = D.DATA_DIR + "corpus_filtered.xml"
LEMMATISED_FILTERED_CORPUS_FILE = D.DATA_DIR + "lemmatised_corpus_filtered.xml"

# --- Statistics & Metrics Files ---
# Basic NLP metrics
TOKEN_FILE = D.STATS_DIR + "tokens_list" + E.FILES_EXTENSION
TF_FILE = D.STATS_DIR + "tf_counts" + E.FILES_EXTENSION
IDF_FILE = D.STATS_DIR + "idf_weights" + E.FILES_EXTENSION
TFIDF_FILE = D.STATS_DIR + "tfidf_scores" + E.FILES_EXTENSION

# Lemmatisation results
SPACY_FILE = D.STATS_DIR + "lemmas_spacy" + E.FILES_EXTENSION
SNOWBALL_FILE = D.STATS_DIR + "lemmas_snowball" + E.FILES_EXTENSION
LEMMAS_TFIDF_FILE = D.STATS_DIR + "lemmas_tfidf_scores" + E.FILES_EXTENSION
LEMMAS_IDF_FILE = D.STATS_DIR + "lemmas_idf_weights" + E.FILES_EXTENSION

# Inverted Index (II)
TITLE_II_FILE = D.INVERTED_DIR + "title_ii" + E.FILES_EXTENSION
TEXT_II_FILE = D.INVERTED_DIR + "text_ii" + E.FILES_EXTENSION
CONTACT_II_FILE = D.INVERTED_DIR + "contact_ii" + E.FILES_EXTENSION
AUTHOR_II_FILE = D.INVERTED_DIR + "author_ii" + E.FILES_EXTENSION
SECTION_II_FILE = D.INVERTED_DIR + "section_ii" + E.FILES_EXTENSION
DATE_II_FILE = D.INVERTED_DIR + "date_ii" + E.FILES_EXTENSION

# --- Diagrams & Visualizations ---
# Zipf's Law Analysis
ZIPF_RAW_DISTRIBUTION_FILE = D.DIAGRAM_DIR + "zipf_distribution_raw" + E.IMG_EXTENSION
ZIPF_FILTERED_DISTRIBUTION_FILE = (
    D.DIAGRAM_DIR + "zipf_distribution_filtered" + E.IMG_EXTENSION
)
ZIPF_SUPERPOSED_DISTRIBUTION_FILE = (
    D.DIAGRAM_DIR + "zipf_distribution_comparison" + E.IMG_EXTENSION
)

# TF-IDF Distribution Analysis
TFIDF_HIST = D.DIAGRAM_DIR + "tfidf_distribution_hist" + E.IMG_EXTENSION
TFIDF_PLOT = D.DIAGRAM_DIR + "tfidf_distribution_plot" + E.IMG_EXTENSION

LEMMTISED_TFIDF_HIST = (
    D.DIAGRAM_DIR + "lemmatised_tfidf_distribution_hist" + E.IMG_EXTENSION
)
LEMMTISED_TFIDF_PLOT = (
    D.DIAGRAM_DIR + "lemmatised_tfidf_distribution_plot" + E.IMG_EXTENSION
)

TFIDF_COMPARISON = D.DIAGRAM_DIR + "tfidf_comparison_hist" + E.IMG_EXTENSION

# Performance Comparison Charts
EXECUTION_TIME_BAR = D.DIAGRAM_DIR + "perf_execution_time" + E.IMG_EXTENSION
VOCAB_SIZE_FILE = D.DIAGRAM_DIR + "perf_vocab_size" + E.IMG_EXTENSION
VOCAB_COMPRESSION_FILE = D.DIAGRAM_DIR + "perf_vocab_compression" + E.IMG_EXTENSION
VOCAB_MEMORY_FILE = D.DIAGRAM_DIR + "perf_vocab_memory_usage" + E.IMG_EXTENSION
