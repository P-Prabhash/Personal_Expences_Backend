from datetime import datetime, timedelta
from sqlalchemy import extract, func
from extensions import db
from models.transaction import Transaction
from models.category import Category
from models.budget import Budget
from utils.date_utils import get_current_time

class AnalyticsService:
    @staticmethod
    def get_income_vs_expense(user_id: int, months: int = 6):
        """Generates chart-friendly monthly income vs expense comparison for the last N months."""
        now = get_current_time()
        chart_data = []

        for i in range(months - 1, -1, -1):
            # Calculate target month/year
            target_date = datetime(now.year, now.month, 1) - timedelta(days=i * 30)
            m = target_date.month
            y = target_date.year

            inc = float(db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
                Transaction.user_id == user_id,
                Transaction.transaction_type == 'INCOME',
                extract('month', Transaction.transaction_date) == m,
                extract('year', Transaction.transaction_date) == y
            ).scalar())

            exp = float(db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
                Transaction.user_id == user_id,
                Transaction.transaction_type == 'EXPENSE',
                extract('month', Transaction.transaction_date) == m,
                extract('year', Transaction.transaction_date) == y
            ).scalar())

            chart_data.append({
                "month_label": target_date.strftime("%b %Y"),
                "month": m,
                "year": y,
                "income": inc,
                "expense": exp
            })

        return chart_data

    @staticmethod
    def get_category_wise_expense(user_id: int, month: int = None, year: int = None):
        now = get_current_time()
        m = month or now.month
        y = year or now.year

        results = db.session.query(
            Transaction.category_id,
            Category.name.label('category_name'),
            Category.color.label('category_color'),
            Category.icon.label('category_icon'),
            func.sum(Transaction.amount).label('total')
        ).join(Category, Transaction.category_id == Category.id).filter(
            Transaction.user_id == user_id,
            Transaction.transaction_type == 'EXPENSE',
            extract('month', Transaction.transaction_date) == m,
            extract('year', Transaction.transaction_date) == y
        ).group_by(Transaction.category_id, Category.name, Category.color, Category.icon).all()

        total_exp = sum(float(r.total) for r in results) or 1.0

        return [
            {
                "category_id": r.category_id,
                "category_name": r.category_name,
                "category_color": r.category_color,
                "category_icon": r.category_icon,
                "total_amount": float(r.total),
                "percentage": round(float(r.total) / total_exp * 100.0, 2)
            }
            for r in results
        ]

    @staticmethod
    def get_spending_trends(user_id: int, days: int = 30):
        """Generates daily spending trends for line charts over the last N days."""
        now = get_current_time()
        start_date = now - timedelta(days=days)

        results = db.session.query(
            func.date(Transaction.transaction_date).label('txn_day'),
            func.sum(Transaction.amount).label('daily_total')
        ).filter(
            Transaction.user_id == user_id,
            Transaction.transaction_type == 'EXPENSE',
            Transaction.transaction_date >= start_date
        ).group_by(func.date(Transaction.transaction_date)).order_by(func.date(Transaction.transaction_date)).all()

        return [
            {
                "date": str(r.txn_day),
                "amount": float(r.daily_total)
            }
            for r in results
        ]
