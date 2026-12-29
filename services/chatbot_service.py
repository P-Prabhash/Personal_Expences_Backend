from extensions import db
from models.chat_history import ChatHistory
from services.financial_queries import answer


class ChatbotService:
    @staticmethod
    def process_message(user_id: int, user_message: str):
        detected_intent, response_text, *charts = answer(user_id, user_message)
        # Save Chat History
        chat_rec = ChatHistory(
            user_id=user_id,
            user_message=user_message,
            assistant_response=response_text,
            detected_intent=detected_intent
        )
        db.session.add(chat_rec)
        db.session.commit()

        return {
            "bars": charts[0] if charts else [],
            "user_message": user_message,
            "assistant_response": response_text,
            "detected_intent": detected_intent,
            "created_at": chat_rec.created_at.isoformat()
        }

    @staticmethod
    def get_chat_history(user_id: int):
        chats = ChatHistory.query.filter_by(user_id=user_id).order_by(ChatHistory.created_at.asc()).all()
        return [c.to_dict() for c in chats]

    @staticmethod
    def clear_chat_history(user_id: int):
        ChatHistory.query.filter_by(user_id=user_id).delete()
        db.session.commit()
        return True
