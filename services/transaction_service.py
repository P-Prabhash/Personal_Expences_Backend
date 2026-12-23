from datetime import datetime
from decimal import Decimal
from extensions import db
from models.transaction import Transaction
from models.transaction_item import TransactionItem
from models.category import Category
from repositories.transaction_repository import TransactionRepository
from services.classification_service import ClassificationService
from services.synchronization_service import SynchronizationService
from utils.date_utils import parse_date

class TransactionService:
    @staticmethod
    def create_transaction(
        user_id: int,
        transaction_type: str,
        amount: float,
        category_id: int = None,
        merchant_name: str = None,
        description: str = None,
        transaction_date_str: str = None,
        payment_mode: str = 'CASH',
        entry_source: str = 'MANUAL',
        document_id: int = None,
        items_data: list = None
    ):
        if amount <= 0:
            return None, "Transaction amount must be greater than zero."

        # Parse date
        dt = parse_date(transaction_date_str) if transaction_date_str else datetime.utcnow()
        if not dt:
            dt = datetime.utcnow()

        # Classification if category_id not provided
        confidence = None
        if not category_id and transaction_type == 'EXPENSE':
            cat, conf = ClassificationService.predict_category(merchant_name, description)
            if cat:
                category_id = cat.id
                confidence = conf

        txn = Transaction(
            user_id=user_id,
            category_id=category_id,
            transaction_type=transaction_type,
            amount=Decimal(str(amount)),
            merchant_name=merchant_name.strip() if merchant_name else None,
            description=description.strip() if description else None,
            transaction_date=dt,
            payment_mode=payment_mode,
            entry_source=entry_source,
            document_id=document_id,
            classification_confidence=confidence
        )

        db.session.add(txn)
        db.session.flush()

        # Add transaction items if provided
        if items_data:
            for item in items_data:
                ti = TransactionItem(
                    transaction_id=txn.id,
                    product_id=item.get('product_id'),
                    product_name=item.get('product_name', 'Item'),
                    quantity=item.get('quantity', 1),
                    unit_price=Decimal(str(item.get('unit_price', amount))),
                    total_amount=Decimal(str(item.get('total_amount', amount)))
                )
                db.session.add(ti)

        db.session.commit()

        # Post transaction side effects
        TransactionService._on_transaction_change(user_id, 'create', txn)

        return txn.to_dict(), None

    @staticmethod
    def update_transaction(transaction_id: int, user_id: int, data: dict):
        txn = TransactionRepository.get_by_id(transaction_id, user_id)
        if not txn:
            return None, "Transaction not found."

        if 'amount' in data:
            amt = float(data['amount'])
            if amt <= 0:
                return None, "Amount must be greater than zero."
            txn.amount = Decimal(str(amt))

        if 'category_id' in data:
            txn.category_id = data['category_id']
        if 'transaction_type' in data:
            txn.transaction_type = data['transaction_type']
        if 'merchant_name' in data:
            txn.merchant_name = data['merchant_name']
        if 'description' in data:
            txn.description = data['description']
        if 'payment_mode' in data:
            txn.payment_mode = data['payment_mode']
        if 'transaction_date' in data:
            dt = parse_date(data['transaction_date'])
            if dt:
                txn.transaction_date = dt

        updated_txn = TransactionRepository.update(txn)

        TransactionService._on_transaction_change(user_id, 'update', updated_txn)

        return updated_txn.to_dict(), None

    @staticmethod
    def delete_transaction(transaction_id: int, user_id: int):
        txn = TransactionRepository.get_by_id(transaction_id, user_id)
        if not txn:
            return None, "Transaction not found."

        txn_dict = txn.to_dict()
        TransactionRepository.delete(txn)

        # Notify socket
        SynchronizationService.notify_transaction_change(user_id, 'delete', txn_dict)

        return True, None

    @staticmethod
    def classify_transaction_input(merchant_name: str, description: str = ""):
        cat, confidence = ClassificationService.predict_category(merchant_name, description)
        if cat:
            return {
                "category_id": cat.id,
                "category_name": cat.name,
                "confidence_score": confidence
            }, None
        return None, "Classification unavailable for given text."

    @staticmethod
    def _on_transaction_change(user_id: int, action: str, txn: Transaction):
        """Triggers real-time events, budget alert evaluations, and sync updates."""
        try:
            # Socket notification
            SynchronizationService.notify_transaction_change(user_id, action, txn.to_dict())

            # Evaluate budget threshold if expense
            if txn.transaction_type == 'EXPENSE' and txn.category_id:
                from services.budget_service import BudgetService
                BudgetService.check_and_notify_budget_alerts(
                    user_id=user_id,
                    category_id=txn.category_id,
                    month=txn.transaction_date.month,
                    year=txn.transaction_date.year
                )
        except Exception as e:
            # Ensure failure in side effects does not break main transaction flow
            pass
