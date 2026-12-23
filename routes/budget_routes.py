from flask import Blueprint
from flask_jwt_extended import jwt_required
from controllers.budget_controller import BudgetController
from middleware.validation_middleware import validate_schema
from schemas.budget_schema import BudgetSchema

budget_bp = Blueprint('budget', __name__, url_prefix='/budgets')

@budget_bp.route('', methods=['GET'])
@jwt_required()
def get_budgets():
    return BudgetController.get_budgets()

@budget_bp.route('', methods=['POST'])
@jwt_required()
@validate_schema(BudgetSchema)
def create_budget():
    return BudgetController.create_budget()

@budget_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
def update_budget(id):
    return BudgetController.update_budget(id)

@budget_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_budget(id):
    return BudgetController.delete_budget(id)

@budget_bp.route('/utilization', methods=['GET'])
@jwt_required()
def get_utilization():
    return BudgetController.get_utilization()

@budget_bp.route('/recommendations', methods=['GET'])
@jwt_required()
def get_recommendations():
    return BudgetController.get_recommendations()
