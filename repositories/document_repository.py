from extensions import db
from models.document import Document
from models.extracted_transaction import ExtractedTransaction

class DocumentRepository:
    @staticmethod
    def get_by_id(document_id: int, user_id: int) -> Document | None:
        return Document.query.filter_by(id=document_id, user_id=user_id).first()

    @staticmethod
    def get_by_hash(user_id: int, file_hash: str) -> Document | None:
        return Document.query.filter_by(user_id=user_id, file_hash=file_hash).first()

    @staticmethod
    def create(document: Document) -> Document:
        db.session.add(document)
        db.session.commit()
        return document

    @staticmethod
    def update(document: Document) -> Document:
        db.session.commit()
        return document

    @staticmethod
    def delete(document: Document) -> None:
        db.session.delete(document)
        db.session.commit()

    @staticmethod
    def get_extracted_transactions(document_id: int):
        return ExtractedTransaction.query.filter_by(document_id=document_id).all()
