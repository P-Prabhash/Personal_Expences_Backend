from datetime import datetime
from extensions import db

class Product(db.Model):
    __tablename__ = 'products'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    owner_user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=True, index=True)  # Nullable for shared products
    barcode = db.Column(db.String(50), nullable=False, index=True)
    product_name = db.Column(db.String(150), nullable=False)
    brand = db.Column(db.String(100), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id', ondelete='SET NULL'), nullable=True)
    reference_price = db.Column(db.Numeric(12, 2), nullable=True)
    data_source = db.Column(db.String(50), default='USER_REGISTERED', nullable=False)  # USER_REGISTERED, OPEN_FOOD_FACTS, SHARED
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'owner_user_id': self.owner_user_id,
            'barcode': self.barcode,
            'product_name': self.product_name,
            'brand': self.brand or '',
            'category_id': self.category_id,
            'category_name': self.category.name if self.category else None,
            'reference_price': float(self.reference_price) if self.reference_price is not None else None,
            'data_source': self.data_source,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
