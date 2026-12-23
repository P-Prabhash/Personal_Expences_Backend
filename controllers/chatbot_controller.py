from flask import request
from flask_jwt_extended import get_jwt_identity
from services.chatbot_service import ChatbotService
from utils.response_utils import success_response, error_response

class ChatbotController:
    @staticmethod
    def send_message():
        user_id = int(get_jwt_identity())
        data = request.get_json() or {}
        user_message = data.get('message', '').strip()
        if not user_message:
            return error_response(message="Message text cannot be empty", status_code=400)

        result = ChatbotService.process_message(user_id, user_message)
        return success_response(data=result, status_code=200)

    @staticmethod
    def get_history():
        user_id = int(get_jwt_identity())
        history = ChatbotService.get_chat_history(user_id)
        return success_response(data=history, status_code=200)

    @staticmethod
    def delete_history():
        user_id = int(get_jwt_identity())
        ChatbotService.clear_chat_history(user_id)
        return success_response(message="Chat history cleared successfully", status_code=200)
