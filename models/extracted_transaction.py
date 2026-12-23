from datetime import datetime
from extensions import db

class ExtractedTransaction(db.Model):
    __tablename__ = 'extracted_transactions'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    document_id = db.Column(db.Integer, db.ForeignKey('documents.id', ondelete='CASCADE'), nullable=False, index=True)
    transaction_date = db.Column(db.DateTime, nullable=True)
    merchant_name = db.Column(db.String(150), nullable=True)
    description = db.Column(db.Text, nullable=True)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    transaction_type = db.Column(db.String(20), default='EXPENSE', nullable=False)  # EXPENSE or INCOME
    payment_mode = db.Column(db.String(50), default='OTHER', nullable=False)
    predicted_category_id = db.Column(db.Integer, db.ForeignKey('categories.id', ondelete='SET NULL'), nullable=True)
    confidence_score = db.Column(db.Float, nullable=True)
    duplicate_status = db.Column(db.Boolean, default=False, nullable=False)
    confirmation_status = db.Column(db.String(20), default='PENDING', nullable=False)  # PENDING, CONFIRMED, REJECTED

    # Relationship
    predicted_category = db.relationship('Category')

    def to_dict(self):
        return {
            'id': self.id,
            'document_id': self.document_id,
            'transaction_date': self.transaction_date.isoformat() if self.transaction_date else None,
            'merchant_name': self.merchant_name or '',
            'description': self.description or '',
            'amount': float(self.amount) if self.amount is not None else 0.0,
            'transaction_type': self.transaction_type,
            'payment_mode': self.payment_mode,
            'predicted_category_id': self.predicted_category_id,
            'predicted_category_name': self.predicted_category.name if self.predicted_category else 'Uncategorized',
            'confidence_score': self.confidence_score,
            'duplicate_status': self.duplicate_status,
            'confirmation_status': self.confirmation_status,
        }
