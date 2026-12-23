from flask import request
from flask_jwt_extended import get_jwt_identity
from services.analytics_service import AnalyticsService
from services.recurring_expense_service import RecurringExpenseService
from utils.response_utils import success_response

class AnalyticsController:
    @staticmethod
    def get_summary():
        user_id = int(get_jwt_identity())
        from services.dashboard_service import DashboardService
        summary = DashboardService.get_dashboard_summary(user_id)
        return success_response(data=summary, status_code=200)

    @staticmethod
    def get_income_expense():
        user_id = int(get_jwt_identity())
        months = request.args.get('months', default=6, type=int)
        chart_data = AnalyticsService.get_income_vs_expense(user_id, months)
        return success_response(data=chart_data, status_code=200)

    @staticmethod
    def get_category_wise():
        user_id = int(get_jwt_identity())
        month = request.args.get('month', type=int)
        year = request.args.get('year', type=int)
        data = AnalyticsService.get_category_wise_expense(user_id, month, year)
        return success_response(data=data, status_code=200)

    @staticmethod
    def get_spending_trends():
        user_id = int(get_jwt_identity())
        days = request.args.get('days', default=30, type=int)
        trends = AnalyticsService.get_spending_trends(user_id, days)
        return success_response(data=trends, status_code=200)

    @staticmethod
    def get_savings():
        user_id = int(get_jwt_identity())
        chart_data = AnalyticsService.get_income_vs_expense(user_id, months=6)
        savings_trend = [
            {
                "month_label": item["month_label"],
                "savings": item["income"] - item["expense"]
            }
            for item in chart_data
        ]
        return success_response(data=savings_trend, status_code=200)

    @staticmethod
    def get_recurring_expenses():
        user_id = int(get_jwt_identity())
        recurring = RecurringExpenseService.detect_recurring_expenses(user_id)
        return success_response(data=recurring, status_code=200)
