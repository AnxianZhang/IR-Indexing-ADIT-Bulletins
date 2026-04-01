import re
from nltk.stem.snowball import SnowballStemmer

stemmer = SnowballStemmer("french")

# ==========================================
# 0. TEST LEXICON
# ==========================================
test_lexicon = {
    "large": "larg",
    "largement": "largement",
    "largesse": "largess",
    "innovation": "innov",
    "technologie": "technolog",
    "information": "inform",
    "informatique": "informat",
    "en": "en" 
}
stem_index = set(test_lexicon.values())

# ==========================================
# ROBUST METHOD (Alternative to prefix)
# ==========================================
def _generate_bigrams(word):
    """Generates 2-character sequences with a boundary symbol $"""
    bounded_word = f"${word}$"
    return set([bounded_word[i:i+2] for i in range(len(bounded_word)-1)])

def _bigram_proximity_score(word1, word2):
    """Calculates similarity between two words via their bigrams (Dice coefficient)"""
    bg1 = _generate_bigrams(word1)
    bg2 = _generate_bigrams(word2)
    
    if not bg1 or not bg2:
        return 0
        
    intersection = bg1.intersection(bg2)
    # Score out of 100 based on the number of common bigrams
    score = (2.0 * len(intersection)) / (len(bg1) + len(bg2)) * 100
    return score

def _levenshtein_distance(w1, w2):
    """Classic Levenshtein distance algorithm"""
    dist = [[0 for _ in range(len(w2) + 1)] for _ in range(len(w1) + 1)]
    for i in range(len(w1) + 1): dist[i][0] = i
    for j in range(len(w2) + 1): dist[0][j] = j
        
    for i in range(1, len(w1) + 1):
        for j in range(1, len(w2) + 1):
            if w1[i-1] == w2[j-1]:
                dist[i][j] = dist[i-1][j-1]
            else:
                dist[i][j] = min(dist[i-1][j]+1, dist[i][j-1]+1, dist[i-1][j-1]+1)
    return dist[len(w1)][len(w2)]

# ==========================================
# ROBUST ANALYSIS PIPELINE
# ==========================================
def _robust_query_correction(query_text, lexicon, index, prox_threshold=40):
    print(f"\n--- Analyzing query: '{query_text}' ---")
    
    raw_words = re.findall(r'\b[a-zàâçéèêëîïôûùüÿñ0-9]+\b', query_text.lower())
    final_result = []
    
    for raw_word in raw_words:
        print(f"\nProcessing term: '{raw_word}'")
        calculated_stem = stemmer.stem(raw_word)
        
        # 3(a). Specific entity (Number)
        if raw_word.isdigit():
            print(f" -> Entity (Number). Kept as is: {raw_word}")
            final_result.append(raw_word)
            continue
            
        # 3(b). Is the term in the stem index?
        if calculated_stem in index:
            print(f" -> Stem found in index. Validated: {calculated_stem}")
            final_result.append(calculated_stem)
            continue
            
        # 3(c). USING BIGRAMS INSTEAD OF PREFIX
        candidates = []
        for lex_word in lexicon.keys():
            score = _bigram_proximity_score(raw_word, lex_word)
            if score >= prox_threshold: 
                candidates.append(lex_word)
                print(f"    * Potential candidate '{lex_word}' (Bigram score: {score:.1f}%)")
                
        # 3(d). Only one candidate
        if len(candidates) == 1:
            best_match = candidates[0]
            print(f" -> Auto-correction: {best_match} -> Returned stem: {lexicon[best_match]}")
            final_result.append(lexicon[best_match])
            
        # 3(e). Multiple candidates -> Levenshtein tie-breaker
        elif len(candidates) > 1:
            best_match = min(candidates, key=lambda c: _levenshtein_distance(raw_word, c))
            print(f" -> Levenshtein decided on: {best_match} -> Returned stem: {lexicon[best_match]}")
            final_result.append(lexicon[best_match])
            
        # 3(f). No candidates
        else:
            print(f" -> ⚠️ Unable to correct.")
            final_result.append(f"[{raw_word}?]")
            
    print(f"\n=> Final corrected query (ready for index): {' '.join(final_result)}\n")

if __name__ == "__main__":
    user_query = input("Please enter your search query: ")
    _robust_query_correction(user_query, test_lexicon, stem_index)