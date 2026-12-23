from datetime import datetime, timedelta
from sqlalchemy import extract, func
from extensions import db
from models.transaction import Transaction
from models.category import Category
from utils.date_utils import get_current_time

class RecommendationService:
    @staticmethod
    def get_budget_recommendations(user_id: int):
        """Generates adaptive personalized budget recommendations directly from MySQL database historical records."""
        now = get_current_time()
        three_months_ago = now - timedelta(days=90)

        cat_averages = db.session.query(
            Transaction.category_id,
            Category.name.label('category_name'),
            func.avg(Transaction.amount).label('avg_txn'),
            func.sum(Transaction.amount).label('total_spent')
        ).join(Category, Transaction.category_id == Category.id).filter(
            Transaction.user_id == user_id,
            Transaction.transaction_type == 'EXPENSE',
            Transaction.transaction_date >= three_months_ago
        ).group_by(Transaction.category_id, Category.name).all()

        recommendations = []
        for cat in cat_averages:
            spent = float(cat.total_spent)
            recommended_budget = round(spent * 0.9, 2)
            tip = f"Based on your 90-day database records in {cat.category_name}, a target budget of ₹{recommended_budget:.2f} helps save 10%."
            recommendations.append({
                "category_id": cat.category_id,
                "category_name": cat.category_name,
                "recommended_budget": recommended_budget,
                "tip": tip
            })

        return recommendations
