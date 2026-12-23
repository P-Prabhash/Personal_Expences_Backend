from models.transaction import Transaction
from models.document import Document
from repositories.document_repository import DocumentRepository

class DuplicateDetectionService:
    @staticmethod
    def is_duplicate_document(user_id: int, file_hash: str) -> bool:
        doc = DocumentRepository.get_by_hash(user_id, file_hash)
        return doc is not None

    @staticmethod
    def check_duplicate_transaction(user_id: int, amount: float, transaction_date, merchant_name: str = None) -> bool:
        """Checks if a similar transaction already exists for the user on the same date and amount."""
        query = Transaction.query.filter(
            Transaction.user_id == user_id,
            Transaction.amount == amount
        )
        if transaction_date:
            query = query.filter(Transaction.transaction_date == transaction_date)
        if merchant_name:
            query = query.filter(Transaction.merchant_name == merchant_name)

        existing = query.first()
        return existing is not None
