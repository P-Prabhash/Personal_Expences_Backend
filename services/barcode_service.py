from datetime import datetime
from decimal import Decimal
from extensions import db
from models.product import Product
from models.transaction import Transaction
from models.transaction_item import TransactionItem
from models.category import Category
from repositories.product_repository import ProductRepository
from services.product_lookup_service import ProductLookupService
from utils.validators import validate_barcode

class BarcodeService:
    @staticmethod
    def validate_and_lookup(barcode: str, user_id: int):
        if not validate_barcode(barcode):
            return None, "Invalid barcode format. Must be an 8 to 14 digit barcode."

        product_data, source = ProductLookupService.lookup_product(barcode, user_id)
        if not product_data:
            return {
                "barcode": barcode,
                "found": False,
                "message": "Product not found. Please enter product details to register."
            }, None

        return {
            "barcode": barcode,
            "found": True,
            "source": source,
            "product": product_data
        }, None

    @staticmethod
    def register_product(user_id: int, barcode: str, product_name: str, brand: str = None, category_id: int = None, reference_price: float = None):
        existing = ProductRepository.find_by_barcode(barcode, user_id)
        if existing and existing.owner_user_id == user_id:
            return None, "Product barcode already registered in your catalogue."

        product = Product(
            owner_user_id=user_id,
            barcode=barcode.strip(),
            product_name=product_name.strip(),
            brand=brand.strip() if brand else None,
            category_id=category_id,
            reference_price=Decimal(str(reference_price)) if reference_price is not None else None,
            data_source='USER_REGISTERED'
        )
        saved = ProductRepository.create_product(product)
        return saved.to_dict(), None

    @staticmethod
    def add_barcode_expense(user_id: int, barcode: str, purchase_price: float, quantity: int = 1, merchant_name: str = None, payment_mode: str = 'CASH', transaction_date_str: str = None):
        if purchase_price <= 0:
            return None, "Purchase price must be greater than zero."

        # Lookup product
        product_data, source = ProductLookupService.lookup_product(barcode, user_id)
        if not product_data:
            return None, "Product barcode not registered. Please register the product first."

        category_id = product_data.get('category_id')
        if not category_id:
            cat = Category.query.filter_by(name='Shopping').first()
            category_id = cat.id if cat else None

        unit_price = Decimal(str(purchase_price))
        qty = int(quantity)
        total_amount = unit_price * qty

        dt = datetime.strptime(transaction_date_str, '%Y-%m-%d') if transaction_date_str else datetime.utcnow()

        txn = Transaction(
            user_id=user_id,
            category_id=category_id,
            transaction_type='EXPENSE',
            amount=total_amount,
            merchant_name=merchant_name or product_data.get('brand') or 'Barcode Scanner',
            description=f"Barcode Purchase: {product_data['product_name']} (x{qty})",
            transaction_date=dt,
            payment_mode=payment_mode,
            entry_source='BARCODE'
        )
        db.session.add(txn)
        db.session.flush()

        # Add Item
        item = TransactionItem(
            transaction_id=txn.id,
            product_id=product_data.get('id'),
            product_name=product_data['product_name'],
            quantity=qty,
            unit_price=unit_price,
            total_amount=total_amount
        )
        db.session.add(item)
        db.session.commit()

        from services.transaction_service import TransactionService
        TransactionService._on_transaction_change(user_id, 'create', txn)
        return txn.to_dict(), None
