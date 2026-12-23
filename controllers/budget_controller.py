from flask import request
from flask_jwt_extended import get_jwt_identity
from repositories.budget_repository import BudgetRepository
from services.budget_service import BudgetService
from services.recommendation_service import RecommendationService
from utils.response_utils import success_response, error_response

class BudgetController:
    @staticmethod
    def get_budgets():
        user_id = int(get_jwt_identity())
        month = request.args.get('month', type=int)
        year = request.args.get('year', type=int)
        from models.budget import Budget
        query = Budget.query.filter_by(user_id=user_id)
        if month:
            query = query.filter_by(month=month)
        if year:
            query = query.filter_by(year=year)
        budgets = query.all()
        return success_response(data=[b.to_dict() for b in budgets], status_code=200)

    @staticmethod
    def create_budget():
        user_id = int(get_jwt_identity())
        data = request.validated_data
        result, err = BudgetService.create_or_update_budget(
            user_id=user_id,
            category_id=data['category_id'],
            month=data['month'],
            year=data['year'],
            budget_amount=data['budget_amount'],
            alert_threshold=data.get('alert_threshold', 80.0)
        )
        if err:
            return error_response(message=err, status_code=400)
        return success_response(data=result, message="Budget created successfully", status_code=201)

    @staticmethod
    def update_budget(id: int):
        user_id = int(get_jwt_identity())
        b = BudgetRepository.get_by_id(id, user_id)
        if not b:
            return error_response(message="Budget not found", status_code=404)
        data = request.get_json() or {}
        if 'budget_amount' in data:
            b.budget_amount = data['budget_amount']
        if 'alert_threshold' in data:
            b.alert_threshold = data['alert_threshold']
        BudgetRepository.update(b)
        return success_response(data=b.to_dict(), message="Budget updated successfully", status_code=200)

    @staticmethod
    def delete_budget(id: int):
        user_id = int(get_jwt_identity())
        b = BudgetRepository.get_by_id(id, user_id)
        if not b:
            return error_response(message="Budget not found", status_code=404)
        BudgetRepository.delete(b)
        return success_response(message="Budget deleted successfully", status_code=200)

    @staticmethod
    def get_utilization():
        user_id = int(get_jwt_identity())
        month = request.args.get('month', type=int)
        year = request.args.get('year', type=int)
        utilization = BudgetService.get_budget_utilization(user_id, month, year)
        return success_response(data=utilization, status_code=200)

    @staticmethod
    def get_recommendations():
        user_id = int(get_jwt_identity())
        recs = RecommendationService.get_budget_recommendations(user_id)
        return success_response(data=recs, status_code=200)
