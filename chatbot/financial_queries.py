from sqlalchemy import extract, func
from extensions import db
from models.transaction import Transaction

class FinancialQueries:
    @staticmethod
    def get_monthly_totals(user_id: int, month: int, year: int):
        inc = db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
            Transaction.user_id == user_id,
            Transaction.transaction_type == 'INCOME',
            extract('month', Transaction.transaction_date) == month,
            extract('year', Transaction.transaction_date) == year
        ).scalar()

        exp = db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
            Transaction.user_id == user_id,
            Transaction.transaction_type == 'EXPENSE',
            extract('month', Transaction.transaction_date) == month,
            extract('year', Transaction.transaction_date) == year
        ).scalar()

        return float(inc), float(exp)
