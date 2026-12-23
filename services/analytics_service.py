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
        """Generates chart-friendly monthly income vs expense comparison."""
        now = get_current_time()

        # Determine anchor date from latest transaction or current time
        latest_txn = Transaction.query.filter_by(user_id=user_id).order_by(Transaction.transaction_date.desc()).first()
        anchor_date = latest_txn.transaction_date if latest_txn and latest_txn.transaction_date else now

        chart_data = []

        for i in range(months - 1, -1, -1):
            month_calc = anchor_date.month - i
            year_calc = anchor_date.year
            while month_calc <= 0:
                month_calc += 12
                year_calc -= 1

            m = month_calc
            y = year_calc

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

            month_dt = datetime(y, m, 1)
            chart_data.append({
                "month_label": month_dt.strftime("%b %Y"),
                "month": m,
                "year": y,
                "income": inc,
                "expense": exp
            })

        return chart_data

    @staticmethod
    def get_category_wise_expense(user_id: int, month: int = None, year: int = None):
        now = get_current_time()

        # Determine target month & year intelligently
        if month is None or year is None:
            target_m = month or now.month
            target_y = year or now.year

            current_count = Transaction.query.filter(
                Transaction.user_id == user_id,
                Transaction.transaction_type == 'EXPENSE',
                extract('month', Transaction.transaction_date) == target_m,
                extract('year', Transaction.transaction_date) == target_y
            ).count()

            if current_count == 0:
                latest_txn = Transaction.query.filter(
                    Transaction.user_id == user_id,
                    Transaction.transaction_type == 'EXPENSE'
                ).order_by(Transaction.transaction_date.desc()).first()
                if latest_txn and latest_txn.transaction_date:
                    m = latest_txn.transaction_date.month
                    y = latest_txn.transaction_date.year
                else:
                    m = target_m
                    y = target_y
            else:
                m = target_m
                y = target_y
        else:
            m = month
            y = year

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

        # Double check: if specific requested month/year has 0 categories, but user has expense transactions, fallback to latest expense month
        if not results:
            latest_txn = Transaction.query.filter(
                Transaction.user_id == user_id,
                Transaction.transaction_type == 'EXPENSE'
            ).order_by(Transaction.transaction_date.desc()).first()
            if latest_txn and latest_txn.transaction_date:
                m = latest_txn.transaction_date.month
                y = latest_txn.transaction_date.year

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
        """Generates daily spending trends for line charts."""
        now = get_current_time()
        latest_txn = Transaction.query.filter_by(user_id=user_id).order_by(Transaction.transaction_date.desc()).first()
        anchor_date = latest_txn.transaction_date if latest_txn and latest_txn.transaction_date else now

        start_date = anchor_date - timedelta(days=days)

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
