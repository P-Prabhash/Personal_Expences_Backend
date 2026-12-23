from services.prediction_service import PredictionService

def test_prediction_insufficient_data(app):
    with app.app_context():
        res, err = PredictionService.generate_expense_forecast(user_id=9999)
        assert res['data_sufficiency'] is False
