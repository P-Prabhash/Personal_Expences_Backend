from flask import request
from flask_jwt_extended import get_jwt_identity
from services.dashboard_service import DashboardService
from utils.response_utils import success_response

class DashboardController:
    @staticmethod
    def get_summary():
        user_id = int(get_jwt_identity())
        month = request.args.get('month', type=int)
        year = request.args.get('year', type=int)
        summary = DashboardService.get_dashboard_summary(user_id, month, year)
        return success_response(data=summary, status_code=200)

    @staticmethod
    def get_recent_transactions():
        user_id = int(get_jwt_identity())
        limit = request.args.get('limit', default=10, type=int)
        recent = DashboardService.get_recent_transactions(user_id, limit)
        return success_response(data={
            "transactions": recent,
            "recent_transactions": recent
        }, status_code=200)

    @staticmethod
    def get_budget_status():
        user_id = int(get_jwt_identity())
        month = request.args.get('month', type=int)
        year = request.args.get('year', type=int)
        from services.budget_service import BudgetService
        utilization = BudgetService.get_budget_utilization(user_id, month, year)
        return success_response(data=utilization, status_code=200)
