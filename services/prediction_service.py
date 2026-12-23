import os
from datetime import datetime
import numpy as np
from sqlalchemy import extract, func
from extensions import db
from models.transaction import Transaction
from models.prediction import Prediction
from utils.date_utils import get_current_time
from utils.logger import logger

class PredictionService:
    @staticmethod
    def generate_expense_forecast(user_id: int):
        """Generates expense predictions using historical monthly averages and Linear Regression trends."""
        now = get_current_time()
        next_month = (now.month % 12) + 1
        next_year = now.year + 1 if next_month == 1 else now.year

        # Fetch past monthly totals for the user
        monthly_totals = db.session.query(
            extract('year', Transaction.transaction_date).label('yr'),
            extract('month', Transaction.transaction_date).label('mn'),
            func.sum(Transaction.amount).label('total')
        ).filter(
            Transaction.user_id == user_id,
            Transaction.transaction_type == 'EXPENSE'
        ).group_by('yr', 'mn').order_by('yr', 'mn').all()

        if not monthly_totals or len(monthly_totals) < 2:
            return {
                "user_id": user_id,
                "data_sufficiency": False,
                "message": "Insufficient historical transaction data to generate expense forecast. At least 2 months of history required."
            }, None

        amounts = [float(m.total) for m in monthly_totals]

        # Linear Regression trend line fitting
        X = np.arange(len(amounts)).reshape(-1, 1)
        y = np.array(amounts)

        # Baseline & trend prediction
        slope, intercept = np.polyfit(X.flatten(), y, 1)
        predicted_val = slope * len(amounts) + intercept
        predicted_amount = max(float(predicted_val), float(np.mean(amounts)))

        # Save prediction record
        pred = Prediction(
            user_id=user_id,
            prediction_month=next_month,
            prediction_year=next_year,
            predicted_amount=round(predicted_amount, 2),
            model_name='LinearRegressionTrend',
            model_version='v1.0'
        )
        db.session.add(pred)
        db.session.commit()

        # Category-wise forecast
        cat_breakdown = db.session.query(
            Transaction.category_id,
            func.avg(Transaction.amount).label('avg_amt')
        ).filter(
            Transaction.user_id == user_id,
            Transaction.transaction_type == 'EXPENSE'
        ).group_by(Transaction.category_id).all()

        cat_forecasts = [
            {
                "category_id": c.category_id,
                "predicted_amount": round(float(c.avg_amt), 2)
            }
            for c in cat_breakdown if c.category_id
        ]

        return {
            "user_id": user_id,
            "prediction_month": next_month,
            "prediction_year": next_year,
            "predicted_amount": round(predicted_amount, 2),
            "model_name": 'LinearRegressionTrend',
            "model_version": 'v1.0',
            "data_sufficiency": True,
            "category_forecasts": cat_forecasts,
            "created_at": pred.created_at.isoformat()
        }, None

    @staticmethod
    def get_prediction_history(user_id: int):
        preds = Prediction.query.filter_by(user_id=user_id).order_by(Prediction.created_at.desc()).all()
        return [p.to_dict() for p in preds]
