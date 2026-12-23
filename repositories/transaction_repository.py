from datetime import datetime
from sqlalchemy import extract
from extensions import db
from models.transaction import Transaction

class TransactionRepository:
    @staticmethod
    def get_by_id(transaction_id: int, user_id: int) -> Transaction | None:
        return Transaction.query.filter_by(id=transaction_id, user_id=user_id).first()

    @staticmethod
    def create(transaction: Transaction) -> Transaction:
        db.session.add(transaction)
        db.session.commit()
        return transaction

    @staticmethod
    def update(transaction: Transaction) -> Transaction:
        db.session.commit()
        return transaction

    @staticmethod
    def delete(transaction: Transaction) -> None:
        db.session.delete(transaction)
        db.session.commit()

    @staticmethod
    def get_user_transactions(
        user_id: int,
        start_date: datetime = None,
        end_date: datetime = None,
        category_id: int = None,
        payment_mode: str = None,
        transaction_type: str = None,
        search_query: str = None,
        page: int = 1,
        per_page: int = 20
    ):
        query = Transaction.query.filter_by(user_id=user_id)

        if start_date:
            query = query.filter(Transaction.transaction_date >= start_date)
        if end_date:
            query = query.filter(Transaction.transaction_date <= end_date)
        if category_id:
            query = query.filter(Transaction.category_id == category_id)
        if payment_mode:
            query = query.filter(Transaction.payment_mode == payment_mode)
        if transaction_type:
            query = query.filter(Transaction.transaction_type == transaction_type)
        if search_query:
            term = f"%{search_query.strip()}%"
            query = query.filter(
                (Transaction.merchant_name.ilike(term)) | (Transaction.description.ilike(term))
            )

        query = query.order_by(Transaction.transaction_date.desc(), Transaction.id.desc())
        return query.paginate(page=page, per_page=per_page, error_out=False)

    @staticmethod
    def get_monthly_transactions(user_id: int, month: int, year: int):
        return Transaction.query.filter(
            Transaction.user_id == user_id,
            extract('month', Transaction.transaction_date) == month,
            extract('year', Transaction.transaction_date) == year
        ).all()
