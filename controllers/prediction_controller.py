from flask import request
from flask_jwt_extended import get_jwt_identity
from services.prediction_service import PredictionService
from utils.response_utils import success_response, error_response

class PredictionController:
    @staticmethod
    def get_next_month():
        user_id = int(get_jwt_identity())
        result, err = PredictionService.generate_expense_forecast(user_id)
        if err:
            return error_response(message=err, status_code=400)
        return success_response(data=result, status_code=200)

    @staticmethod
    def get_category_wise():
        user_id = int(get_jwt_identity())
        result, err = PredictionService.generate_expense_forecast(user_id)
        if err:
            return error_response(message=err, status_code=400)
        cat_forecasts = result.get('category_forecasts', []) if result else []
        return success_response(data=cat_forecasts, status_code=200)

    @staticmethod
    def get_history():
        user_id = int(get_jwt_identity())
        history = PredictionService.get_prediction_history(user_id)
        return success_response(data=history, status_code=200)

    @staticmethod
    def generate_prediction():
        user_id = int(get_jwt_identity())
        result, err = PredictionService.generate_expense_forecast(user_id)
        if err:
            return error_response(message=err, status_code=400)
        return success_response(data=result, message="Forecast generated successfully", status_code=200)
