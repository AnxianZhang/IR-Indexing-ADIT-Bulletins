import corpus
import segmenter
from loader.html_parser import parse_all_file_raw_data

parsed_file_data = parse_all_file_raw_data()
corpus.create_corpus(parsed_file_data)

segmenter.segment()
