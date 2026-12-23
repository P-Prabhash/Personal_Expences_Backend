from datetime import datetime
from sqlalchemy import extract, func
from extensions import db
from models.transaction import Transaction
from models.budget import Budget
from utils.date_utils import get_current_time

class DashboardService:
    @staticmethod
    def get_dashboard_summary(user_id: int, month: int = None, year: int = None):
        now = get_current_time()

        m = month or now.month
        y = year or now.year

        # Total Income & Expenses for selected month/year
        income_query = db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
            Transaction.user_id == user_id,
            Transaction.transaction_type == 'INCOME',
            extract('month', Transaction.transaction_date) == m,
            extract('year', Transaction.transaction_date) == y
        ).scalar()

        expense_query = db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
            Transaction.user_id == user_id,
            Transaction.transaction_type == 'EXPENSE',
            extract('month', Transaction.transaction_date) == m,
            extract('year', Transaction.transaction_date) == y
        ).scalar()

        total_income = float(income_query)
        total_expenses = float(expense_query)

        # UNCONDITIONAL FALLBACK: If requested month/year has no transactions (e.g. frontend sent 2025 query but data is in 2026),
        # automatically fallback to the user's latest transaction's month and year!
        if total_income == 0 and total_expenses == 0:
            latest_txn = Transaction.query.filter_by(user_id=user_id).order_by(Transaction.transaction_date.desc()).first()
            if latest_txn and latest_txn.transaction_date:
                m = latest_txn.transaction_date.month
                y = latest_txn.transaction_date.year

                total_income = float(db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
                    Transaction.user_id == user_id,
                    Transaction.transaction_type == 'INCOME',
                    extract('month', Transaction.transaction_date) == m,
                    extract('year', Transaction.transaction_date) == y
                ).scalar())

                total_expenses = float(db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
                    Transaction.user_id == user_id,
                    Transaction.transaction_type == 'EXPENSE',
                    extract('month', Transaction.transaction_date) == m,
                    extract('year', Transaction.transaction_date) == y
                ).scalar())

        net_savings = total_income - total_expenses
        savings_percentage = (net_savings / total_income * 100.0) if total_income > 0 else 0.0

        # Budget summary
        total_budget = float(db.session.query(func.coalesce(func.sum(Budget.budget_amount), 0)).filter(
            Budget.user_id == user_id,
            Budget.month == m,
            Budget.year == y
        ).scalar())

        remaining_budget = max(total_budget - total_expenses, 0.0)
        budget_utilization = (total_expenses / total_budget * 100.0) if total_budget > 0 else 0.0

        # Highest spending category
        highest_cat = db.session.query(
            Transaction.category_id,
            func.sum(Transaction.amount).label('cat_sum')
        ).filter(
            Transaction.user_id == user_id,
            Transaction.transaction_type == 'EXPENSE',
            extract('month', Transaction.transaction_date) == m,
            extract('year', Transaction.transaction_date) == y
        ).group_by(Transaction.category_id).order_by(func.sum(Transaction.amount).desc()).first()

        highest_spending_category = "None"
        if highest_cat and highest_cat.category_id:
            from models.category import Category
            cat = Category.query.get(highest_cat.category_id)
            if cat:
                highest_spending_category = cat.name

        return {
            "month": m,
            "year": y,
            "total_income": total_income,
            "total_expenses": total_expenses,
            "net_savings": net_savings,
            "savings_percentage": round(savings_percentage, 2),
            "monthly_budget": total_budget,
            "remaining_budget": remaining_budget,
            "budget_utilization_percentage": round(budget_utilization, 2),
            "highest_spending_category": highest_spending_category
        }

    @staticmethod
    def get_recent_transactions(user_id: int, limit: int = 10):
        txns = Transaction.query.filter_by(user_id=user_id).order_by(
            Transaction.transaction_date.desc(), Transaction.id.desc()
        ).limit(limit).all()
        return [t.to_dict() for t in txns]
