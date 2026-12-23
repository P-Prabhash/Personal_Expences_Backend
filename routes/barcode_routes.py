from flask import Blueprint
from flask_jwt_extended import jwt_required
from controllers.barcode_controller import BarcodeController
from middleware.validation_middleware import validate_schema
from schemas.product_schema import BarcodeValidateSchema, BarcodeExpenseSchema

barcode_bp = Blueprint('barcode', __name__, url_prefix='/barcode')

@barcode_bp.route('/validate', methods=['POST'])
@jwt_required()
@validate_schema(BarcodeValidateSchema)
def validate_barcode():
    return BarcodeController.validate_barcode()

@barcode_bp.route('/add-expense', methods=['POST'])
@jwt_required()
@validate_schema(BarcodeExpenseSchema)
def add_barcode_expense():
    return BarcodeController.add_barcode_expense()
