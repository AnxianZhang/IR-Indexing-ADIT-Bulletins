from nltk.stem.snowball import SnowballStemmer

import core
import stats
import loader.xlm_parser as xlmp
from common import utils

stemmer = SnowballStemmer("french")

utils.create_all_needed_directories()

core.create_corpus()

corpus_data = xlmp.get_corpus_data()

core.segment(corpus_data)
stop_words = core.generate_filtered_corpus()

lemma_stats_results = core.lemmatise(stemmer)

core.lemmatise_then_segment(corpus_data, stemmer)
stemmed_stop_words = core.generate_final_lemmatized_corpus(stemmer)

stats.generate_corpus_statistics()
stats.generate_lemma_statistics(lemma_stats_results)

core.create_all_inverted_index()

user_query = input("Please enter your query: ")
core.handle_request(stemmer, stop_words, user_query)
