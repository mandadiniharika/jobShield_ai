"""
JobShield AI - ML Model Training Pipeline
Trains a Logistic Regression classifier on TF-IDF features from job postings dataset.
Saves model/fraud_model.pkl and model/vectorizer.pkl.
"""

import os
from pathlib import Path
import pandas as pd
import numpy as np
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report
)

BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "datasets" / "job_postings_train.csv"
MODEL_DIR = BASE_DIR / "model"
MODEL_PATH = MODEL_DIR / "fraud_model.pkl"
VECTORIZER_PATH = MODEL_DIR / "vectorizer.pkl"

TEXT_COLUMNS = [
    "title",
    "location",
    "department",
    "salary_range",
    "company_profile",
    "description",
    "requirements",
    "benefits",
    "employment_type",
    "required_experience",
    "required_education",
    "industry",
    "function"
]


def combine_text_features(df: pd.DataFrame) -> pd.Series:
    """Combines all relevant text columns into a single normalized text representation."""
    available_cols = [col for col in TEXT_COLUMNS if col in df.columns]
    print(f"Combining columns: {available_cols}")

    combined = df[available_cols].fillna("").astype(str).agg(" ".join, axis=1)
    # Basic cleanup: collapse multiple whitespace
    return combined.str.replace(r"\s+", " ", regex=True).str.strip()


def train_model(force: bool = False):
    """
    Executes the ML training pipeline:
    1. Loads dataset
    2. Validates columns
    3. Combines text fields and cleans missing values
    4. Trains TF-IDF vectorizer and Logistic Regression
    5. Evaluates metrics (Accuracy, Precision, Recall, F1, ROC-AUC, Confusion Matrix)
    6. Saves fraud_model.pkl and vectorizer.pkl
    """
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    if not force and MODEL_PATH.exists() and VECTORIZER_PATH.exists():
        print(f"Model and vectorizer already exist at {MODEL_DIR}. Skipping retraining.")
        return

    if not DATASET_PATH.exists():
        raise FileNotFoundError(f"Training dataset not found at {DATASET_PATH}")

    print(f"Loading dataset from {DATASET_PATH}...")
    df = pd.read_csv(DATASET_PATH)

    if "fraudulent" not in df.columns:
        raise ValueError("Dataset missing required target column 'fraudulent'")

    # Drop rows without label
    df = df.dropna(subset=["fraudulent"])
    df["fraudulent"] = df["fraudulent"].astype(int)

    print(f"Dataset shape: {df.shape}")
    print(f"Class distribution:\n{df['fraudulent'].value_counts().to_dict()}")

    X_text = combine_text_features(df)
    y = df["fraudulent"].values

    X_train_raw, X_test_raw, y_train, y_test = train_test_split(
        X_text, y, test_size=0.2, random_state=42, stratify=y
    )

    print("Fitting TF-IDF Vectorizer...")
    vectorizer = TfidfVectorizer(
        lowercase=True,
        stop_words="english",
        ngram_range=(1, 2),
        max_features=50000,
        min_df=2,
        max_df=0.95,
        sublinear_tf=True
    )

    X_train = vectorizer.fit_transform(X_train_raw)
    X_test = vectorizer.transform(X_test_raw)

    print("Training Logistic Regression classifier (balanced class weights)...")
    model = LogisticRegression(
        max_iter=1000,
        class_weight="balanced",
        random_state=42
    )
    model.fit(X_train, y_train)

    # Evaluation
    print("\n--- Model Evaluation on Test Set ---")
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, zero_division=0)
    rec = recall_score(y_test, y_pred, zero_division=0)
    f1 = f1_score(y_test, y_pred, zero_division=0)
    roc_auc = roc_auc_score(y_test, y_prob)
    cm = confusion_matrix(y_test, y_pred)

    print(f"Accuracy:         {acc:.4f}")
    print(f"Precision:        {prec:.4f}")
    print(f"Recall:           {rec:.4f}")
    print(f"F1-Score:         {f1:.4f}")
    print(f"ROC-AUC:          {roc_auc:.4f}")
    print(f"Confusion Matrix:\n{cm}")
    print("\nClassification Report:\n", classification_report(y_test, y_pred, zero_division=0))

    # Save artifacts
    print(f"Saving vectorizer to {VECTORIZER_PATH}...")
    joblib.dump(vectorizer, VECTORIZER_PATH)

    print(f"Saving model to {MODEL_PATH}...")
    joblib.dump(model, MODEL_PATH)

    print("Training and persistence complete successfully!")


if __name__ == "__main__":
    train_model(force=True)
