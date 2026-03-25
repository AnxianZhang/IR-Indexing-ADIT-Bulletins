from nltk.stem.snowball import SnowballStemmer

import corpus
import lemmatiser
import loader.xlm_parser as xlmp
import segmenter
from common import utils
from stats import corpus_analyser
from stats import lemmas_analyser

stemmer = SnowballStemmer("french")

utils.create_all_needed_directories()

corpus.create_corpus()

corpus_data = xlmp.get_corpus_data()

segmenter.segment(corpus_data)
corpus.generate_filtered_corpus()

original_size, spacy_exec_time, spacy_size, snowball_exec_time, snowball_size = (
    lemmatiser.lemmatise(stemmer)
)

segmenter.lemmatise_then_segment(corpus_data, stemmer)
corpus.generate_final_lemmatized_corpus(stemmer)

corpus_analyser.generate_corpus_statistics()
lemmas_analyser.generate_lemma_statistics(
    [spacy_exec_time, snowball_exec_time], [original_size, spacy_size, snowball_size]
)
