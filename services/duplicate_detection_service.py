from models.transaction import Transaction
from models.document import Document


class DuplicateDetectionService:

    @staticmethod
    def is_duplicate_document(
        user_id: int,
        file_hash: str
    ) -> bool:

        # Failed documents can be uploaded again.
        # Other existing documents remain protected
        # against duplicate uploads.

        existing_document = Document.query.filter(
            Document.user_id == user_id,
            Document.file_hash == file_hash,
            Document.processing_status != 'FAILED'
        ).first()

        return existing_document is not None

    @staticmethod
    def check_duplicate_transaction(
        user_id: int,
        amount: float,
        transaction_date,
        merchant_name: str = None
    ) -> bool:

        query = Transaction.query.filter(
            Transaction.user_id == user_id,
            Transaction.amount == amount
        )

        if transaction_date:
            query = query.filter(
                Transaction.transaction_date == transaction_date
            )

        if merchant_name:
            query = query.filter(
                Transaction.merchant_name == merchant_name
            )

        existing = query.first()

        return existing is not None