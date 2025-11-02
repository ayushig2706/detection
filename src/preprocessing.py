

# preprocessing.py
import re
import string

def normalize_text(text):
    """
    Normalize text by lowercasing, replacing common leet / obfuscated
    substitutions, removing punctuation, and stripping extra spaces.
    """
    # Lowercase
    text = text.lower()

    # --- 1. Replace common leet / obfuscated substitutions ---
    substitutions = {
        '@': 'a',
        '$': 's',
        '!': 'i',
        '1': 'i',
        '3': 'e',
        '0': 'o',
        '7': 't',
        '5': 's',
        '4': 'a',
        '8': 'b',  # Common leet: 8 for B/b
        '9': 'g',  # Common leet: 9 for G/g
        '2': 'z'   # Common leet: 2 for Z/z
    }
    
    for symbol, letter in substitutions.items():
        text = text.replace(symbol, letter)

    # --- 2. Remove all remaining punctuation and symbols ---
    # This pattern removes anything that is NOT a letter, number, or space.
    # We use string.punctuation here just as a reminder, but the regex 
    # below handles most of it, effectively removing repeated symbols like !!! or ***.
    text = re.sub(r'[^a-zA-Z0-9\s]', '', text)

    # --- 3. Remove extra spaces ---
    text = re.sub(r'\s+', ' ', text).strip()

    return text

# You can optionally remove the following test line in the final file
# print(normalize_text("H3ll0 W0rld! Th!$ iS @ t3st."))
