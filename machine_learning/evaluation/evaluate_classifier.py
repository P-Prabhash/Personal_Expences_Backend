import os
import sys
import pandas as pd

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import joblib
from machine_learning.preprocessing.text_preprocessing import clean_text

def evaluate():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    dataset_path = os.path.join(base_dir, 'datasets', 'expense_transactions.csv')
    model_path = os.path.join(base_dir, 'saved_models', 'expense_classifier.joblib')
    vectorizer_path = os.path.join(base_dir, 'saved_models', 'vectorizer.joblib')

    if not os.path.exists(model_path) or not os.path.exists(vectorizer_path):
        print("Trained model files missing. Run train_classifier.py first.")
        return

    df = pd.read_csv(dataset_path)
    df['clean_text'] = df['text'].apply(clean_text)

    try:
        from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

        model = joblib.load(model_path)
        vectorizer = joblib.load(vectorizer_path)

        X_vec = vectorizer.transform(df['clean_text'])
        y_true = df['category']
        y_pred = model.predict(X_vec)

        print("=== MODEL EVALUATION METRICS ===")
        print(f"Accuracy: {accuracy_score(y_true, y_pred):.4f}")
        print("\nClassification Report:\n", classification_report(y_true, y_pred))
        print("\nConfusion Matrix:\n", confusion_matrix(y_true, y_pred))
    except Exception as e:
        print(f"Evaluation notice: {str(e)}")

if __name__ == '__main__':
    evaluate()
