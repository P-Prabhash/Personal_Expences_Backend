from datetime import datetime
from sqlalchemy import extract, func
from extensions import db
from models.transaction import Transaction
from models.category import Category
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

        # Category Wise Breakdown
        cat_results = db.session.query(
            Transaction.category_id,
            Category.name.label('category_name'),
            Category.color.label('category_color'),
            func.sum(Transaction.amount).label('total')
        ).join(Category, Transaction.category_id == Category.id).filter(
            Transaction.user_id == user_id,
            Transaction.transaction_type == 'EXPENSE',
            extract('month', Transaction.transaction_date) == m,
            extract('year', Transaction.transaction_date) == y
        ).group_by(Transaction.category_id, Category.name, Category.color).all()

        total_cat_exp = sum(float(r.total) for r in cat_results) or 1.0
        category_wise_list = [
            {
                "category_name": r.category_name,
                "amount": float(r.total),
                "percentage": round(float(r.total) / total_cat_exp * 100.0, 2),
                "color": r.category_color
            }
            for r in cat_results
        ]

        # Highest spending category
        highest_spending_category = "None"
        if cat_results:
            top_cat = max(cat_results, key=lambda x: x.total)
            highest_spending_category = top_cat.category_name

        # Recent Transactions
        recent_txns = Transaction.query.filter_by(user_id=user_id).order_by(
            Transaction.transaction_date.desc(), Transaction.id.desc()
        ).limit(10).all()
        recent_list = [t.to_dict() for t in recent_txns]

        return {
            "month": m,
            "year": y,
            "total_income": total_income,
            "total_expenses": total_expenses,
            "total_expense": total_expenses,
            "net_savings": net_savings,
            "savings_percentage": round(savings_percentage, 2),
            "monthly_budget": total_budget,
            "remaining_budget": remaining_budget,
            "budget_utilization": round(budget_utilization, 2),
            "budget_utilization_percentage": round(budget_utilization, 2),
            "highest_spending_category": highest_spending_category,
            "category_wise": category_wise_list,
            "category_breakdown": category_wise_list,
            "recent_transactions": recent_list
        }

    @staticmethod
    def get_recent_transactions(user_id: int, limit: int = 10):
        txns = Transaction.query.filter_by(user_id=user_id).order_by(
            Transaction.transaction_date.desc(), Transaction.id.desc()
        ).limit(limit).all()
        return [t.to_dict() for t in txns]
