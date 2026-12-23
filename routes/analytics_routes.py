from flask import Blueprint
from flask_jwt_extended import jwt_required
from controllers.analytics_controller import AnalyticsController

analytics_bp = Blueprint('analytics', __name__, url_prefix='/analytics')

@analytics_bp.route('/summary', methods=['GET'])
@jwt_required()
def get_summary():
    return AnalyticsController.get_summary()

@analytics_bp.route('/income-expense', methods=['GET'])
@jwt_required()
def get_income_expense():
    return AnalyticsController.get_income_expense()

@analytics_bp.route('/category-wise', methods=['GET'])
@jwt_required()
def get_category_wise():
    return AnalyticsController.get_category_wise()

@analytics_bp.route('/spending-trends', methods=['GET'])
@jwt_required()
def get_spending_trends():
    return AnalyticsController.get_spending_trends()

@analytics_bp.route('/savings', methods=['GET'])
@jwt_required()
def get_savings():
    return AnalyticsController.get_savings()

@analytics_bp.route('/recurring-expenses', methods=['GET'])
@jwt_required()
def get_recurring_expenses():
    return AnalyticsController.get_recurring_expenses()
