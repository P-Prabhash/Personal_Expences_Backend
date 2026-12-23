from extensions import db
from models.product import Product

class ProductRepository:
    @staticmethod
    def find_by_barcode(barcode: str, user_id: int) -> Product | None:
        # First check user's custom product catalog
        user_prod = Product.query.filter_by(barcode=barcode, owner_user_id=user_id).first()
        if user_prod:
            return user_prod
        # Fallback to trusted shared catalog (owner_user_id IS NULL)
        shared_prod = Product.query.filter_by(barcode=barcode, owner_user_id=None).first()
        return shared_prod

    @staticmethod
    def create_product(product: Product) -> Product:
        db.session.add(product)
        db.session.commit()
        return product

    @staticmethod
    def update_product(product: Product) -> Product:
        db.session.commit()
        return product

    @staticmethod
    def get_user_products(user_id: int):
        return Product.query.filter(
            (Product.owner_user_id == user_id) | (Product.owner_user_id.is_(None))
        ).all()
