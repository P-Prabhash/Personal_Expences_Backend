from flask import Blueprint
from flask_jwt_extended import jwt_required
from controllers.prediction_controller import PredictionController

prediction_bp = Blueprint('prediction', __name__, url_prefix='/predictions')

@prediction_bp.route('/next-month', methods=['GET'])
@jwt_required()
def get_next_month():
    return PredictionController.get_next_month()

@prediction_bp.route('/category-wise', methods=['GET'])
@jwt_required()
def get_category_wise():
    return PredictionController.get_category_wise()

@prediction_bp.route('/history', methods=['GET'])
@jwt_required()
def get_history():
    return PredictionController.get_history()

@prediction_bp.route('/generate', methods=['POST'])
@jwt_required()
def generate_prediction():
    return PredictionController.generate_prediction()
