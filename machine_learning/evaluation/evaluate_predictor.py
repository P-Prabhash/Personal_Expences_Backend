import os
import sys
import pandas as pd
import numpy as np

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import joblib

def evaluate_predictor():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    dataset_path = os.path.join(base_dir, 'datasets', 'historical_expenses.csv')
    model_path = os.path.join(base_dir, 'saved_models', 'expense_predictor.joblib')

    if not os.path.exists(model_path):
        print("Predictor model file missing. Run train_predictor.py first.")
        return

    df = pd.read_csv(dataset_path)
    monthly_totals = df.groupby(['year', 'month'])['amount'].sum().reset_index()

    X = np.arange(len(monthly_totals)).reshape(-1, 1)
    y_true = monthly_totals['amount'].values

    try:
        from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

        model = joblib.load(model_path)
        y_pred = model.predict(X)

        print("=== PREDICTOR EVALUATION METRICS ===")
        print(f"MAE:  {mean_absolute_error(y_true, y_pred):.2f}")
        print(f"RMSE: {np.sqrt(mean_squared_error(y_true, y_pred)):.2f}")
        print(f"R²:   {r2_score(y_true, y_pred):.4f}")
    except Exception as e:
        print(f"Predictor evaluation notice: {str(e)}")

if __name__ == '__main__':
    evaluate_predictor()
