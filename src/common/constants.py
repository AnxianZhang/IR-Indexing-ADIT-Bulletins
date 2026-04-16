# --- Base Directories ---
OUTPUT_DIR = "out/"
INPUT_DIR = "BULLETINS/"

DATA_DIR = OUTPUT_DIR + "data/"
STATS_DIR = OUTPUT_DIR + "stats/"
DIAGRAM_DIR = OUTPUT_DIR + "figures/"
INVERTED_DIR = OUTPUT_DIR + "inverted_index/"

# --- Corpus Files (Data) ---
CORPUS_FILE = DATA_DIR + "corpus_full.xml"
FILTERED_CORPUS_FILE = DATA_DIR + "corpus_filtered.xml"
LEMMATISED_FILTERED_CORPUS_FILE = DATA_DIR + "lemmatised_corpus_filtered.xml"

# --- Statistics & Metrics Files (.tsv) ---
FILES_EXTENSION = ".tsv"

# Basic NLP metrics
TOKEN_FILE = STATS_DIR + "tokens_list" + FILES_EXTENSION
TF_FILE = STATS_DIR + "tf_counts" + FILES_EXTENSION
IDF_FILE = STATS_DIR + "idf_weights" + FILES_EXTENSION
TFIDF_FILE = STATS_DIR + "tfidf_scores" + FILES_EXTENSION

# Lemmatisation results
SPACY_FILE = STATS_DIR + "lemmas_spacy" + FILES_EXTENSION
SNOWBALL_FILE = STATS_DIR + "lemmas_snowball" + FILES_EXTENSION
LEMMAS_TFIDF_FILE = STATS_DIR + "lemmas_tfidf_scores" + FILES_EXTENSION
LEMMAS_IDF_FILE = STATS_DIR + "lemmas_idf_weights" + FILES_EXTENSION

# Inverted Index (II)
TITLE_II_FILE = INVERTED_DIR + "title_ii" + FILES_EXTENSION
TEXT_II_FILE = INVERTED_DIR + "text_ii" + FILES_EXTENSION
CONTACT_II_FILE = INVERTED_DIR + "contact_ii" + FILES_EXTENSION
AUTHOR_II_FILE = INVERTED_DIR + "author_ii" + FILES_EXTENSION
DATE_II_FILE = INVERTED_DIR + "date_ii" + FILES_EXTENSION

# --- Diagrams & Visualizations (.jpg) ---
IMG_EXTENSION = ".jpg"

# Zipf's Law Analysis
ZIPF_RAW_DISTRIBUTION_FILE = DIAGRAM_DIR + "zipf_distribution_raw" + IMG_EXTENSION
ZIPF_FILTERED_DISTRIBUTION_FILE = (
    DIAGRAM_DIR + "zipf_distribution_filtered" + IMG_EXTENSION
)
ZIPF_SUPERPOSED_DISTRIBUTION_FILE = (
    DIAGRAM_DIR + "zipf_distribution_comparison" + IMG_EXTENSION
)

# TF-IDF Distribution Analysis
TFIDF_HIST = DIAGRAM_DIR + "tfidf_distribution_hist" + IMG_EXTENSION
TFIDF_PLOT = DIAGRAM_DIR + "tfidf_distribution_plot" + IMG_EXTENSION

LEMMTISED_TFIDF_HIST = (
    DIAGRAM_DIR + "lemmatised_tfidf_distribution_hist" + IMG_EXTENSION
)
LEMMTISED_TFIDF_PLOT = (
    DIAGRAM_DIR + "lemmatised_tfidf_distribution_plot" + IMG_EXTENSION
)

TFIDF_COMPARISON = DIAGRAM_DIR + "tfidf_comparison_hist" + IMG_EXTENSION

# Performance Comparison Charts
EXECUTION_TIME_BAR = DIAGRAM_DIR + "perf_execution_time" + IMG_EXTENSION
VOCAB_SIZE_FILE = DIAGRAM_DIR + "perf_vocab_size" + IMG_EXTENSION
VOCAB_COMPRESSION_FILE = DIAGRAM_DIR + "perf_vocab_compression" + IMG_EXTENSION
VOCAB_MEMORY_FILE = DIAGRAM_DIR + "perf_vocab_memory_usage" + IMG_EXTENSION
