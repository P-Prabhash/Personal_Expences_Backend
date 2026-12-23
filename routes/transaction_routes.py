from flask import Blueprint
from flask_jwt_extended import jwt_required
from controllers.transaction_controller import TransactionController
from middleware.validation_middleware import validate_schema
from schemas.transaction_schema import TransactionSchema

transaction_bp = Blueprint('transaction', __name__)

@transaction_bp.route('/transactions', methods=['GET'])
@jwt_required()
def get_transactions():
    return TransactionController.get_transactions()

@transaction_bp.route('/transactions', methods=['POST'])
@jwt_required()
@validate_schema(TransactionSchema)
def create_transaction():
    return TransactionController.create_transaction()

@transaction_bp.route('/transactions/<int:id>', methods=['GET'])
@jwt_required()
def get_transaction_by_id(id):
    return TransactionController.get_transaction_by_id(id)

@transaction_bp.route('/transactions/<int:id>', methods=['PUT'])
@jwt_required()
def update_transaction(id):
    return TransactionController.update_transaction(id)

@transaction_bp.route('/transactions/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_transaction(id):
    return TransactionController.delete_transaction(id)

@transaction_bp.route('/transactions/classify', methods=['POST'])
@jwt_required()
def classify_transaction():
    return TransactionController.classify_transaction()

@transaction_bp.route('/categories', methods=['GET'])
@jwt_required()
def get_categories():
    return TransactionController.get_categories()
