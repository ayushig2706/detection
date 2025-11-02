

# model_tarining.py
import pandas as pd
from sklearn.model_selection import train_test_split
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    TrainingArguments,
    Trainer,
    EarlyStoppingCallback
)
from peft import LoraConfig, get_peft_model
import torch
from pathlib import Path
import os
import shutil # Added for deleting temporary folder
import sys


def train_model():
    model_name = "bert-base-multilingual-cased"
    tokenizer = AutoTokenizer.from_pretrained(model_name)

    # ✅ Read CSV dataset
    # We use 'parent.parent' because model_training.py is inside 'src'
    # In src/regex_filter.py (around line 9)
    # In src/model_training.py (around line 18)
    csv_path = Path(__file__).resolve().parent.parent / "data" / "abusivenewdataset.csv"
    
    # Correcting the path assumption: files are at project root, not inside 'data' folder
    # Assuming 'abusive_dataset_final.csv' is in the project root directory
    if not csv_path.exists():
        # Fallback to check if it's in a 'data' subfolder, based on previous code
        csv_path_data = Path(__file__).resolve().parent.parent / "data" / "abusivenewdataset.csv"
        if csv_path_data.exists():
            csv_path = csv_path_data
        else:
            raise FileNotFoundError(
                f"Dataset not found at expected paths. Checked: {Path(__file__).resolve().parent.parent / 'abusivenewdataset.csv'} and {csv_path_data}"
            )

    # Try multiple encodings if needed
    try:
        df = pd.read_csv(csv_path, encoding="utf-8")
    except UnicodeDecodeError:
        try:
            df = pd.read_csv(csv_path, encoding="latin-1")
        except Exception:
            df = pd.read_csv(csv_path, encoding="cp1252", engine="python")

    df = df.dropna(subset=["text", "label"])

    # Ensure numeric labels
    if df["label"].dtype.kind in "iubf":
        df["label"] = df["label"].astype(int)
    else:
        codes, uniques = pd.factorize(df["label"])
        df["label"] = codes
        label_map = {str(u): int(i) for i, u in enumerate(uniques)}
        print(f"Label mapping used: {label_map}")

    # ✅ Split dataset
    train_texts, val_texts, train_labels, val_labels = train_test_split(
        df["text"].tolist(), df["label"].tolist(), test_size=0.2, random_state=42
    )

    def tokenize_fn(texts):
        return tokenizer(texts, truncation=True, padding="max_length", max_length=128)

    train_encodings = tokenize_fn(train_texts)
    val_encodings = tokenize_fn(val_texts)

    class AbuseDataset(torch.utils.data.Dataset):
        def __init__(self, encodings, labels):
            self.encodings = encodings
            self.labels = labels

        def __getitem__(self, idx):
            item = {k: torch.tensor(v[idx]) for k, v in self.encodings.items()}
            item["labels"] = torch.tensor(self.labels[idx])
            return item

        def __len__(self):
            return len(self.labels)

    train_dataset = AbuseDataset(train_encodings, train_labels)
    val_dataset = AbuseDataset(val_encodings, val_labels)

    # ✅ Base model + LoRA fine-tuning
    base_model = AutoModelForSequenceClassification.from_pretrained(model_name, num_labels=2)

    lora_config = LoraConfig(
        r=8,
        lora_alpha=16,
        target_modules=["query", "value"],
        lora_dropout=0.05,
        bias="none",
        task_type="SEQ_CLS",
    )

    model = get_peft_model(base_model, lora_config)

    # ✅ Training arguments (Modified output_dir)
    training_args = TrainingArguments(
        output_dir="./temp_trainer_output", # ⬅️ Using a simple, temporary folder for Trainer logs/checkpoints
        evaluation_strategy="epoch",
        save_strategy="epoch",
        num_train_epochs=6, 
        per_device_train_batch_size=8,
        per_device_eval_batch_size=8,
        learning_rate=2e-4,
        logging_dir="./temp_trainer_output/logs",
        logging_steps=50,
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss",
        save_total_limit=2,
    )

    # ✅ Trainer with EarlyStopping
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        callbacks=[EarlyStoppingCallback(early_stopping_patience=2)],
    )

    print("🚀 Training started for 6 epochs (with early stopping)...")
    trainer.train()
    print("✅ Training complete! Saving model...")

    # ---------------------------------
    # ✅ FINAL SAVE AND CLEANUP BLOCK
    # ---------------------------------
    FINAL_MODEL_DIR = "models/lora_model" 

    # 1. Ensure the final directory exists (should be at project root)
    os.makedirs(FINAL_MODEL_DIR, exist_ok=True) 

    # 2. Save the final model weights and tokenizer to the correct location
    model.save_pretrained(FINAL_MODEL_DIR) 
    tokenizer.save_pretrained(FINAL_MODEL_DIR)

    # 3. Clean up the temporary Trainer output directory
    if os.path.exists("./temp_trainer_output"):
        shutil.rmtree("./temp_trainer_output")

    print(f"🎉 Model trained and saved successfully to: {FINAL_MODEL_DIR}!")


if __name__ == "__main__":
    train_model()