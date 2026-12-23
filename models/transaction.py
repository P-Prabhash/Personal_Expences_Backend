from datetime import datetime
from extensions import db

class Transaction(db.Model):
    __tablename__ = 'transactions'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id', ondelete='SET NULL'), nullable=True, index=True)
    transaction_type = db.Column(db.String(20), nullable=False, index=True)  # EXPENSE or INCOME
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    merchant_name = db.Column(db.String(150), nullable=True, index=True)
    description = db.Column(db.Text, nullable=True)
    transaction_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, index=True)
    payment_mode = db.Column(db.String(50), default='CASH', nullable=False)  # CASH, UPI, CARD, NET_BANKING, OTHER
    entry_source = db.Column(db.String(50), default='MANUAL', nullable=False)  # MANUAL, BARCODE, BANK_STATEMENT, etc.
    document_id = db.Column(db.Integer, db.ForeignKey('documents.id', ondelete='SET NULL'), nullable=True)
    classification_confidence = db.Column(db.Float, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    items = db.relationship('TransactionItem', backref='transaction', lazy='joined', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'category_id': self.category_id,
            'category_name': self.category.name if self.category else 'Uncategorized',
            'category_icon': self.category.icon if self.category else 'help',
            'category_color': self.category.color if self.category else '#9E9E9E',
            'transaction_type': self.transaction_type,
            'amount': float(self.amount),
            'merchant_name': self.merchant_name or '',
            'description': self.description or '',
            'transaction_date': self.transaction_date.isoformat() if self.transaction_date else None,
            'payment_mode': self.payment_mode,
            'entry_source': self.entry_source,
            'document_id': self.document_id,
            'classification_confidence': self.classification_confidence,
            'items': [item.to_dict() for item in self.items],
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
