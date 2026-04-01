import re
from typing import List, Dict, Set
from nltk.stem.snowball import SnowballStemmer

class RobustSpellChecker:
    """
    A professional-grade, optimized spell checker using precomputed bigram 
    indexes and memory-efficient Levenshtein distance.
    """
    
    def __init__(self, lexicon: Dict[str, str]):
        self.stemmer = SnowballStemmer("french")
        self.lexicon = lexicon
        self.stem_index = set(lexicon.values())
        
        # OPTIMIZATION 1: Precompute all lexicon bigrams ONCE at startup
        print("⚙️ Initializing SpellChecker and precomputing bigram index...")
        self.lexicon_bigrams: Dict[str, Set[str]] = {
            word: self._generate_bigrams(word) for word in lexicon.keys()
        }

    @staticmethod
    def _generate_bigrams(word: str) -> Set[str]:
        """Generates 2-character sequences with a boundary symbol $"""
        bounded = f"${word}$"
        return {bounded[i:i+2] for i in range(len(bounded)-1)}

    @staticmethod
    def _bigram_proximity_score(query_bigrams: Set[str], lex_bigrams: Set[str]) -> float:
        """Calculates similarity via Dice coefficient using precomputed sets"""
        if not query_bigrams or not lex_bigrams:
            return 0.0
        intersection = query_bigrams.intersection(lex_bigrams)
        return (2.0 * len(intersection)) / (len(query_bigrams) + len(lex_bigrams)) * 100

    @staticmethod
    def _levenshtein_distance(s1: str, s2: str) -> int:
        """
        OPTIMIZATION 2: Memory-efficient Levenshtein.
        Instead of an N*M matrix, it only keeps the two current rows in memory.
        """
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
        """Analyzes and corrects the user query."""
        print(f"\n--- Analyzing query: '{query_text}' ---")
        
        raw_words = re.findall(r'\b[a-zàâçéèêëîïôûùüÿñ0-9]+\b', query_text.lower())
        final_result = []
        
        for raw_word in raw_words:
            print(f"\nProcessing term: '{raw_word}'")
            calculated_stem = self.stemmer.stem(raw_word)
            
            if raw_word.isdigit():
                print(f" -> Entity (Number). Kept as is: {raw_word}")
                final_result.append(raw_word)
                continue
                
            if calculated_stem in self.stem_index:
                print(f" -> Stem found in index. Validated: {calculated_stem}")
                final_result.append(calculated_stem)
                continue
                
            # Compute query bigrams only once per word
            query_bigrams = self._generate_bigrams(raw_word)
            
            # Fast lookup using precomputed lexicon bigrams
            candidates = []
            for lex_word, lex_bigrams in self.lexicon_bigrams.items():
                score = self._bigram_proximity_score(query_bigrams, lex_bigrams)
                if score >= prox_threshold: 
                    candidates.append(lex_word)
                    
            if len(candidates) == 1:
                best_match = candidates[0]
                print(f" -> Auto-correction: {best_match} -> Returned stem: {self.lexicon[best_match]}")
                final_result.append(self.lexicon[best_match])
                
            elif len(candidates) > 1:
                best_match = min(candidates, key=lambda c: self._levenshtein_distance(raw_word, c))
                print(f" -> Levenshtein decided on: {best_match} -> Returned stem: {self.lexicon[best_match]}")
                final_result.append(self.lexicon[best_match])
                
            else:
                print(f" -> ⚠️ Unable to correct.")
                final_result.append(f"[{raw_word}?]")
                
        print(f"\n=> Final corrected query: {' '.join(final_result)}\n")
        return final_result

# ==========================================
# USAGE EXAMPLE
# ==========================================
if __name__ == "__main__":
    test_lexicon = {
        "large": "larg", "largement": "largement", "largesse": "largess",
        "innovation": "innov", "technologie": "technolog", 
        "information": "inform", "informatique": "informat", "en": "en" 
    }
    
    # 1. Instantiate the checker (precomputes data)
    checker = RobustSpellChecker(test_lexicon)
    
    # 2. Run queries instantly
    user_query = input("\nPlease enter your search query: ")
    checker.process_query(user_query)