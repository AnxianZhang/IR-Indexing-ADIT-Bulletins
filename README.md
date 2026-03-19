# Setup
### Dependencies
Please install all need library, that are specified in [requirements file](./requirements.txt)
You can do that by running this command :
```bash
pip install -r requirements.txt
```

# Output files
This project will generate different output files (normally in `/output` directory), helping us to take decisions :
 - `corpus.xml` (Raw Data) : aggregated content (id, title, text, date, ...) from all source files.
 - `tokens.tsv` (Tokenization) : cleaned list of every word found in each document.
 - `tf.tsv` (Term Frequency) : counts occurrences of a word within a specific document
 - `idf.tsv` (Inverse Document Frequency) : weights the rarity of a word across the entire corpus
 - `tfidf.tsv` (Final Score): the product of TF × IDF, identifying the most relevant keywords for each document.
