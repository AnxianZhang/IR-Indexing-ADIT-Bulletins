import corpus
import corpus_analyser
import segmenter
from common import utils

utils.create_all_needed_directories()

corpus.create_corpus()
segmenter.segment()
corpus.generate_filtered_corpus()

corpus_analyser.generate_statistics()
