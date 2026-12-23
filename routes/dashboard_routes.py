from flask import Blueprint
from flask_jwt_extended import jwt_required
from controllers.dashboard_controller import DashboardController

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')

@dashboard_bp.route('/summary', methods=['GET'])
@jwt_required()
def get_summary():
    return DashboardController.get_summary()

@dashboard_bp.route('/recent-transactions', methods=['GET'])
@jwt_required()
def get_recent_transactions():
    return DashboardController.get_recent_transactions()

@dashboard_bp.route('/budget-status', methods=['GET'])
@jwt_required()
def get_budget_status():
    return DashboardController.get_budget_status()
