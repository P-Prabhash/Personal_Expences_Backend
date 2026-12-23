import requests
from flask import current_app
from models.product import Product
from models.category import Category
from repositories.product_repository import ProductRepository
from utils.logger import logger

class ProductLookupService:
    @staticmethod
    def lookup_product(barcode: str, user_id: int):
        barcode = barcode.strip()
        # 1. Database Lookup (User & Shared)
        product = ProductRepository.find_by_barcode(barcode, user_id)
        if product:
            logger.info(f"Product barcode {barcode} found in database.")
            return product.to_dict(), "DATABASE"

        # 2. External API Lookup (Open Food Facts) if enabled
        if current_app.config.get('PRODUCT_API_ENABLED', True):
            try:
                url = f"https://world.openfoodfacts.org/api/v0/product/{barcode}.json"
                response = requests.get(url, timeout=current_app.config.get('PRODUCT_API_TIMEOUT', 10))
                if response.status_code == 200:
                    data = response.json()
                    if data.get('status') == 1 and 'product' in data:
                        prod_data = data['product']
                        name = prod_data.get('product_name') or prod_data.get('product_name_en') or 'External Scanned Product'
                        brand = prod_data.get('brands', 'Generic')

                        # Default food category if missing
                        food_cat = Category.query.filter_by(name='Food').first()

                        return {
                            'id': None,
                            'barcode': barcode,
                            'product_name': name,
                            'brand': brand,
                            'category_id': food_cat.id if food_cat else None,
                            'category_name': food_cat.name if food_cat else 'Food',
                            'reference_price': None,  # Open Food Facts does not supply verified actual user transaction prices
                            'data_source': 'OPEN_FOOD_FACTS'
                        }, "OPEN_FOOD_FACTS"
            except Exception as e:
                logger.warning(f"External product API lookup failed for {barcode}: {str(e)}")

        return None, "NOT_FOUND"
