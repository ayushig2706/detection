

# regex_filter.py
import re
from rapidfuzz import fuzz

# -----------------------------------------------
# 🛑 BASE ABUSIVE WORDS (STATIC HARDCODED LIST)
# This list contains ONLY explicit slurs. Dynamic loading is GONE.
# -----------------------------------------------
BASE_ABUSIVE_WORDS = [
    # English Slurs
    "fuck", "shit", "bitch", "asshole", "bastard", "dog", 
    # Hindi/Hinglish Slurs
    "madarchod", "bhenchod", "chutiya", "gaand", "loda", "lauda", "randi",
    "chut", "chudai", "chudaye", 
    # Abbreviations
    "bkl", "bc", "mkc"
]

# -----------------------------------------------
# 🛑 OBFUSCATED PATTERNS (STATIC HARDCODED LIST)
# -----------------------------------------------
OBFUSCATED_PATTERNS = [
    r"\bf[\W_]*[u\*@#v]+[\W_]*[ckq]+[\W_]*k\b",     # fuck
    r"\bs[\W_]*h[\W_]*i[\W_]*t\b",                   # shit
    r"\bb[\W_]*i[\W_]*t[\W_]*c[\W_]*h\b",            # bitch
    r"\ba[\W_]*s[\W_]*s[\W_]*h[\W_]*o[\W_]*l[\W_]*e\b",  # asshole
    r"\bb[\W_]*a[\W_]*s[\W_]*t[\W_]*a[\W_]*r[\W_]*d\b",  # bastard
    r"\bd[\W_]*o[\W_]*g\b",                              # dog
    r"\bm[\W_]*a[\W_]*d[\W_]*a[\W_]*r[\W_]*c[\W_]*h[\W_]*o[\W_]*d\b", # madarchod
    r"\bb[\W_]*h[\W_]*e[\W_]*n[\W_]*c[\W_]*h[\W_]*o[\W_]*d\b",        # bhenchod
    r"\bc[\W_]*h[\W_]*u[\W_]*t[\W_]*i[\W_]*y[\W_]*a\b",               # chutiya
    r"\bg[\W_]*a[\W_]*a[\W_]*n[\W_]*d\b",                             # gaand
    r"\bl[\W_]*a[\W_]*u[\W_]*d[\W_]*a\b",                            # lauda
    r"\br[\W_]*a[\W_]*n[\W_]*d[\W_]*i\b",                             # randi
    r"\bc[\W_]*h[\W_]*u[\W_]*t\b",                                   # chut
    r"b[\W_]*c",        # bc (No word boundary)
    r"b[\W_]*k[\W_]*l", # bkl (No word boundary)
    r"m[\W_]*k[\W_]*c", # mkc (No word boundary)
]

# -----------------------------------------------
# ✅ Direct check function
# -----------------------------------------------
def contains_direct_word(text):
    """Check if any word in text exactly matches a hardcoded abusive word."""
    text_words = re.findall(r"[a-zA-Z\u0900-\u097F]+", text.lower())
    for w in text_words:
        if w in BASE_ABUSIVE_WORDS:
            return True
    return False

# -----------------------------------------------
# ✅ Obfuscation detection function
# -----------------------------------------------
def contains_obfuscation(text):
    """Detects obfuscated variants using hardcoded patterns."""
    text_lower = text.lower()
    for pattern in OBFUSCATED_PATTERNS:
        if re.search(pattern, text_lower, flags=re.IGNORECASE):
            return True
    return False

# -----------------------------------------------
# ✅ Fuzzy similarity detection function
# -----------------------------------------------
def contains_fuzzy_abuse(text, threshold=65):
    """Detects obfuscated or misspelled abusive words using fuzzy ratio."""
    for abusive in BASE_ABUSIVE_WORDS:
        similarity = fuzz.partial_ratio(abusive, text)
        if similarity >= threshold:
            return True
    return False


