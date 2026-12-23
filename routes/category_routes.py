from flask import Blueprint
from flask_jwt_extended import jwt_required
from controllers.transaction_controller import TransactionController

category_bp = Blueprint('category', __name__)

@category_bp.route('/categories', methods=['GET'])
@jwt_required()
def get_categories():
    return TransactionController.get_categories()
