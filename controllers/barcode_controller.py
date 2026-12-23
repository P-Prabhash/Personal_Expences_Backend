from flask import request
from flask_jwt_extended import get_jwt_identity
from services.barcode_service import BarcodeService
from repositories.product_repository import ProductRepository
from utils.response_utils import success_response, error_response

class BarcodeController:
    @staticmethod
    def validate_barcode():
        user_id = int(get_jwt_identity())
        data = request.validated_data
        result, err = BarcodeService.validate_and_lookup(data['barcode'], user_id)
        if err:
            return error_response(message=err, status_code=400)
        return success_response(data=result, status_code=200)

    @staticmethod
    def lookup_product_by_barcode(code: str):
        user_id = int(get_jwt_identity())
        result, err = BarcodeService.validate_and_lookup(code, user_id)
        if err:
            return error_response(message=err, status_code=400)
        return success_response(data=result, status_code=200)

    @staticmethod
    def register_product():
        user_id = int(get_jwt_identity())
        data = request.validated_data
        result, err = BarcodeService.register_product(
            user_id=user_id,
            barcode=data['barcode'],
            product_name=data['product_name'],
            brand=data.get('brand'),
            category_id=data.get('category_id'),
            reference_price=data.get('reference_price')
        )
        if err:
            return error_response(message=err, status_code=400)
        return success_response(data=result, message="Product registered successfully", status_code=201)

    @staticmethod
    def get_user_products():
        user_id = int(get_jwt_identity())
        prods = ProductRepository.get_user_products(user_id)
        return success_response(data=[p.to_dict() for p in prods], status_code=200)

    @staticmethod
    def update_product(id: int):
        user_id = int(get_jwt_identity())
        prod = ProductRepository.find_by_id(id, user_id) if hasattr(ProductRepository, 'find_by_id') else None
        if not prod:
            return error_response(message="Product not found", status_code=404)
        data = request.get_json() or {}
        if 'product_name' in data:
            prod.product_name = data['product_name']
        if 'brand' in data:
            prod.brand = data['brand']
        if 'category_id' in data:
            prod.category_id = data['category_id']
        ProductRepository.update_product(prod)
        return success_response(data=prod.to_dict(), message="Product updated successfully", status_code=200)

    @staticmethod
    def add_barcode_expense():
        user_id = int(get_jwt_identity())
        data = request.validated_data
        result, err = BarcodeService.add_barcode_expense(
            user_id=user_id,
            barcode=data['barcode'],
            purchase_price=data['purchase_price'],
            quantity=data.get('quantity', 1),
            merchant_name=data.get('merchant_name'),
            payment_mode=data.get('payment_mode', 'CASH'),
            transaction_date_str=data.get('transaction_date')
        )
        if err:
            return error_response(message=err, status_code=400)
        return success_response(data=result, message="Barcode expense added successfully", status_code=201)
