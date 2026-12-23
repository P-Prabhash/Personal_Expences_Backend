from extensions import db
from models.product import Product
from models.category import Category
from utils.logger import logger

def seed_initial_products():
    """Seeds sample trusted shared products into the database if missing."""
    sample_products = [
        {
            "barcode": "8901030386014",
            "product_name": "Maggi 2-Minute Instant Noodle 280g",
            "brand": "Nestle",
            "category_name": "Food",
            "reference_price": 50.00,
            "data_source": "SHARED"
        },
        {
            "barcode": "8901030700018",
            "product_name": "Amul Taaza Toned Milk 1L",
            "brand": "Amul",
            "category_name": "Food",
            "reference_price": 54.00,
            "data_source": "SHARED"
        },
        {
            "barcode": "8901030000000",
            "product_name": "Britannia Good Day Biscuits",
            "brand": "Britannia",
            "category_name": "Food",
            "reference_price": 30.00,
            "data_source": "SHARED"
        },
        {
            "barcode": "8901058000001",
            "product_name": "Classmate Notebook 172 Pages",
            "brand": "Classmate",
            "category_name": "Education",
            "reference_price": 70.00,
            "data_source": "SHARED"
        },
        {
            "barcode": "8901030800001",
            "product_name": "Dettol Antiseptic Liquid 250ml",
            "brand": "Dettol",
            "category_name": "Healthcare",
            "reference_price": 140.00,
            "data_source": "SHARED"
        }
    ]

    added = 0
    for item in sample_products:
        existing = Product.query.filter_by(barcode=item['barcode'], owner_user_id=None).first()
        if not existing:
            category = Category.query.filter_by(name=item['category_name']).first()
            prod = Product(
                owner_user_id=None,
                barcode=item['barcode'],
                product_name=item['product_name'],
                brand=item['brand'],
                category_id=category.id if category else None,
                reference_price=item['reference_price'],
                data_source=item['data_source']
            )
            db.session.add(prod)
            added += 1

    if added > 0:
        db.session.commit()
        logger.info(f"Imported {added} default shared products.")
    else:
        logger.info("Shared product catalogue already populated.")
