# inference.py
from transformers import AutoModelForSequenceClassification, AutoTokenizer
from src.preprocessing import normalize_text
from peft import PeftModel
import torch
import os
import re
from rapidfuzz import fuzz # Ensure rapidfuzz is installed

# -----------------------------------------------
# 🛑 STATIC FILTER LOGIC INJECTION (FINAL FIX) 🛑
# This list is STATIC and prevents false positives on names.
# -----------------------------------------------
BASE_ABUSIVE_WORDS = [
    "fuck", "shit", "bitch", "asshole", "bastard", "dog", 
    "madarchod", "bhenchod", "chutiya", "gaand", "loda", "lauda", "randi",
    "chut", "chudai", "chudaye", 
    "bkl", "bc", "mkc"
]

OBFUSCATED_PATTERNS = [
    r"\bf[\W_]*[u\*@#v]+[\W_]*[ckq]+[\W_]*k\b",
    r"\bs[\W_]*h[\W_]*i[\W_]*t\b",
    r"\bb[\W_]*i[\W_]*t[\W_]*c[\W_]*h\b",
    r"\ba[\W_]*s[\W_]*s[\W_]*h[\W_]*o[\W_]*l[\W_]*e\b",
    r"\bb[\W_]*a[\W_]*s[\W_]*t[\W_]*a[\W_]*r[\W_]*d\b",
    r"\bd[\W_]*o[\W_]*g\b",
    r"\bm[\W_]*a[\W_]*d[\W_]*a[\W_]*r[\W_]*c[\W_]*h[\W_]*o[\W_]*d\b",
    r"\bb[\W_]*h[\W_]*e[\W_]*n[\W_]*c[\W_]*h[\W_]*o[\W_]*d\b",
    r"\bc[\W_]*h[\W_]*u[\W_]*t[\W_]*i[\W_]*y[\W_]*a\b",
    r"\bg[\W_]*a[\W_]*a[\W_]*n[\W_]*d\b",
    r"\bl[\W_]*a[\W_]*u[\W_]*d[\W_]*a\b",
    r"\br[\W_]*a[\W_]*n[\W_]*d[\W_]*i\b",
    r"\bc[\W_]*h[\W_]*u[\W_]*t\b",
    r"b[\W_]*c",
    r"b[\W_]*k[\W_]*l",
    r"m[\W_]*k[\W_]*c",
]

def contains_obfuscation(text):
    text_lower = text.lower()
    for pattern in OBFUSCATED_PATTERNS:
        if re.search(pattern, text_lower, flags=re.IGNORECASE):
            return True
    return False

def contains_fuzzy_abuse(text, threshold=65):
    for abusive in BASE_ABUSIVE_WORDS:
        similarity = fuzz.partial_ratio(abusive, text)
        if similarity >= threshold:
            return True
    return False
# --- 🛑 END STATIC FILTER LOGIC INJECTION 🛑 ---


# -------------------------------\r\n
# Load Model and Tokenizer (Code from your original file)
# -------------------------------\r\n
model_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models", "lora_model")
base_model = "bert-base-multilingual-cased"

model = AutoModelForSequenceClassification.from_pretrained(base_model, num_labels=2)
tokenizer = AutoTokenizer.from_pretrained(base_model)

if os.path.exists(model_dir):
    model = PeftModel.from_pretrained(model, model_dir)
model.eval()

# -------------------------------\r\n
# Prediction Function (Code from your original file)
# -------------------------------\r\n
def predict_comment(comment):
    text = normalize_text(comment)

    # Pre-clean symbols to help fuzzy logic
    clean_text = re.sub(r"[^a-zA-Z\u0900-\u097F]", "", text.lower())

    # Step 1: Direct word / Regex / Fuzzy detection (USES INJECTED LOGIC)
    # The call to contains_direct_word is removed as it's redundant with fuzzy logic
    if (
        contains_obfuscation(text)
        or contains_fuzzy_abuse(clean_text)
    ):
        print("⚠️ Abusive term detected (direct, obfuscated, or fuzzy)!")
        return "abusive"

    # Step 2: Model-based prediction
    inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True)
    with torch.no_grad():
        outputs = model(**inputs)
        probs = torch.nn.functional.softmax(outputs.logits, dim=1)
        confidence, predicted_class = torch.max(probs, dim=1)

    confidence = confidence.item()
    prediction = predicted_class.item()

    # Step 3: Confidence threshold logic
    if confidence < 0.7:
        return "uncertain"
    elif prediction == 1:
        return "abusive"
    else:
        return "non-abusive"


