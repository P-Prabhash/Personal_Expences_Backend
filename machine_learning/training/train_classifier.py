import os
import sys
import pandas as pd

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import joblib
from machine_learning.preprocessing.text_preprocessing import clean_text

def train_and_save_classifier():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    dataset_path = os.path.join(base_dir, 'datasets', 'expense_transactions.csv')
    saved_models_dir = os.path.join(base_dir, 'saved_models')
    os.makedirs(saved_models_dir, exist_ok=True)

    if not os.path.exists(dataset_path):
        print(f"Dataset missing at {dataset_path}")
        return

    df = pd.read_csv(dataset_path)
    df['clean_text'] = df['text'].apply(clean_text)

    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.linear_model import LogisticRegression

        X = df['clean_text']
        y = df['category']

        vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1)
        X_vec = vectorizer.fit_transform(X)

        model = LogisticRegression(max_iter=1000)
        model.fit(X_vec, y)

        joblib.dump(model, os.path.join(saved_models_dir, 'expense_classifier.joblib'))
        joblib.dump(vectorizer, os.path.join(saved_models_dir, 'vectorizer.joblib'))
        print("Expense classifier model & vectorizer trained and saved successfully.")

    except Exception as e:
        print(f"Scikit-learn model training notice: {str(e)}")
        print("System fallback classification active.")

if __name__ == '__main__':
    train_and_save_classifier()
