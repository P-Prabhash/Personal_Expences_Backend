from flask import Blueprint
from flask_jwt_extended import jwt_required
from controllers.barcode_controller import BarcodeController
from middleware.validation_middleware import validate_schema
from schemas.product_schema import ProductSchema

product_bp = Blueprint('product', __name__, url_prefix='/products')

@product_bp.route('/barcode/<string:code>', methods=['GET'])
@jwt_required()
def lookup_barcode(code):
    return BarcodeController.lookup_product_by_barcode(code)

@product_bp.route('', methods=['POST'])
@jwt_required()
@validate_schema(ProductSchema)
def register_product():
    return BarcodeController.register_product()

@product_bp.route('', methods=['GET'])
@jwt_required()
def get_products():
    return BarcodeController.get_user_products()

@product_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
def update_product(id):
    return BarcodeController.update_product(id)
