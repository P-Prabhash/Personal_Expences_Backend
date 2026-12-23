from flask import Blueprint
from flask_jwt_extended import jwt_required
from controllers.chatbot_controller import ChatbotController

chatbot_bp = Blueprint('chatbot', __name__, url_prefix='/chatbot')

@chatbot_bp.route('/message', methods=['POST'])
@jwt_required()
def send_message():
    return ChatbotController.send_message()

@chatbot_bp.route('/history', methods=['GET'])
@jwt_required()
def get_history():
    return ChatbotController.get_history()

@chatbot_bp.route('/history', methods=['DELETE'])
@jwt_required()
def delete_history():
    return ChatbotController.delete_history()
