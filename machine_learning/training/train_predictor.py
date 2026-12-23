import os
import sys
import pandas as pd
import numpy as np

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import joblib

def train_expense_predictor():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    dataset_path = os.path.join(base_dir, 'datasets', 'historical_expenses.csv')
    saved_models_dir = os.path.join(base_dir, 'saved_models')
    os.makedirs(saved_models_dir, exist_ok=True)

    if not os.path.exists(dataset_path):
        print(f"Dataset missing at {dataset_path}")
        return

    df = pd.read_csv(dataset_path)
    monthly_totals = df.groupby(['year', 'month'])['amount'].sum().reset_index()

    X = np.arange(len(monthly_totals)).reshape(-1, 1)
    y = monthly_totals['amount'].values

    try:
        from sklearn.ensemble import RandomForestRegressor
        model = RandomForestRegressor(n_estimators=50, random_state=42)
        model.fit(X, y)
        joblib.dump(model, os.path.join(saved_models_dir, 'expense_predictor.joblib'))
        print("Expense predictor model trained and saved successfully.")
    except Exception as e:
        print(f"Scikit-learn predictor training notice: {str(e)}")
        print("Linear trend predictor fallback active.")

if __name__ == '__main__':
    train_expense_predictor()
