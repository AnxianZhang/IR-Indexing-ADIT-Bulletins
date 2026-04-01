import re
import time
from typing import List, Dict, Set
from nltk.stem.snowball import SnowballStemmer

# ==========================================
# 1. CORE ENGINE (Robust Spell Checker)
# ==========================================
class RobustSpellChecker:
    def __init__(self, lexicon: Dict[str, str]):
        self.stemmer = SnowballStemmer("french")
        self.lexicon = lexicon
        self.stem_index = set(lexicon.values())
        
        print("⚙️ Precomputing bigram index for the entire ADIT corpus...")
        start_time = time.perf_counter()
        self.lexicon_bigrams: Dict[str, Set[str]] = {
            word: self._generate_bigrams(word) for word in lexicon.keys()
        }
        elapsed = time.perf_counter() - start_time
        print(f"✅ Bigram index ready in {elapsed:.2f} seconds.")

    @staticmethod
    def _generate_bigrams(word: str) -> Set[str]:
        bounded = f"${word}$"
        return {bounded[i:i+2] for i in range(len(bounded)-1)}

    @staticmethod
    def _bigram_proximity_score(query_bigrams: Set[str], lex_bigrams: Set[str]) -> float:
        if not query_bigrams or not lex_bigrams:
            return 0.0
        intersection = query_bigrams.intersection(lex_bigrams)
        return (2.0 * len(intersection)) / (len(query_bigrams) + len(lex_bigrams)) * 100

    @staticmethod
    def _levenshtein_distance(s1: str, s2: str) -> int:
        if len(s1) < len(s2):
            return RobustSpellChecker._levenshtein_distance(s2, s1)
        if len(s2) == 0:
            return len(s1)

        previous_row = range(len(s2) + 1)
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row
            
        return previous_row[-1]

    def process_query(self, query_text: str, prox_threshold: float = 40.0) -> List[str]:
        raw_words = re.findall(r'\b[a-zàâçéèêëîïôûùüÿñ0-9]+\b', query_text.lower())
        final_result = []
        
        for raw_word in raw_words:
            calculated_stem = self.stemmer.stem(raw_word)
            
            if raw_word.isdigit():
                final_result.append(raw_word)
                continue
                
            if calculated_stem in self.stem_index:
                final_result.append(calculated_stem)
                continue
                
            query_bigrams = self._generate_bigrams(raw_word)
            
            candidates = []
            for lex_word, lex_bigrams in self.lexicon_bigrams.items():
                score = self._bigram_proximity_score(query_bigrams, lex_bigrams)
                if score >= prox_threshold: 
                    candidates.append(lex_word)
                    
            if len(candidates) == 1:
                best_match = candidates[0]
                print(f" -> 🔧 Corrected '{raw_word}' to '{best_match}'")
                final_result.append(self.lexicon[best_match])
                
            elif len(candidates) > 1:
                best_match = min(candidates, key=lambda c: self._levenshtein_distance(raw_word, c))
                print(f" -> 🔧 Corrected '{raw_word}' to '{best_match}' (Levenshtein)")
                final_result.append(self.lexicon[best_match])
                
            else:
                print(f" -> ⚠️ Unknown word: '{raw_word}'")
                final_result.append(f"[{raw_word}?]")
                
        print(f"\n=> Search ready: {' '.join(final_result)}\n")
        return final_result

# ==========================================
# 2. ADIT CORPUS LOADER
# ==========================================
def _load_adit_lexicon(filepath: str) -> Dict[str, str]:
    """Loads the ADIT lexicon mapping original words to their stems."""
    lexicon = {}
    print(f"📂 Loading ADIT lexicon from {filepath}...")
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            for line in f:
                parts = line.strip().split('\t')
                if len(parts) == 2:
                    word, stem = parts
                    lexicon[word] = stem
        print(f"✅ Successfully loaded {len(lexicon)} unique words.")
    except FileNotFoundError:
        print(f"❌ Error: File '{filepath}' not found.")
        print("Please ensure you run the TD3 script first to generate the stem file.")
    return lexicon

# ==========================================
# 3. INTERACTIVE SEARCH LOOP
# ==========================================
if __name__ == "__main__":
    # Assurez-vous que le chemin correspond à votre fichier généré au TD3
    ADIT_FILEPATH = "out/snowball_racines.tsv" 
    
    adit_lexicon = _load_adit_lexicon(ADIT_FILEPATH)
    
    if adit_lexicon:
        # Initialisation du correcteur avec le vrai dictionnaire
        checker = RobustSpellChecker(adit_lexicon)
        
        print("\n" + "="*50)
        print("🚀 ADIT SMART SEARCH ENGINE READY")
        print("="*50)
        
        # Boucle interactive
        while True:
            user_input = input("Search ADIT (or type 'exit' to quit): ")
            if user_input.lower() in ['exit', 'quit', 'q']:
                print("Goodbye!")
                break
                
            start_search = time.perf_counter()
            checker.process_query(user_input)
            end_search = time.perf_counter()
            print(f"(Query processed in {(end_search - start_search) * 1000:.2f} ms)")
            print("-" * 50)