from extensions import socketio
from utils.logger import logger

class SynchronizationService:
    @staticmethod
    def emit_to_user(user_id: int, event_name: str, payload: dict):
        """Emits a Socket.IO event exclusively to the specified user's private room."""
        try:
            room_name = f"user_{user_id}"
            socketio.emit(event_name, payload, room=room_name)
            logger.info(f"Emitted Socket.IO event '{event_name}' to room '{room_name}'.")
        except Exception as e:
            logger.error(f"Failed to emit Socket.IO event '{event_name}': {str(e)}")

    @staticmethod
    def notify_transaction_change(user_id: int, action: str, transaction_data: dict):
        payload = {
            'action': action,
            'transaction': transaction_data
        }
        SynchronizationService.emit_to_user(user_id, {'create': 'transaction_created', 'delete': 'transaction_deleted'}.get(action, 'transaction_updated'), payload)
        SynchronizationService.emit_to_user(user_id, 'dashboard_updated', {'reason': f'transaction_{action}'})

    @staticmethod
    def notify_budget_alert(user_id: int, alert_data: dict):
        SynchronizationService.emit_to_user(user_id, 'budget_alert', alert_data)

    @staticmethod
    def notify_document_processed(user_id: int, document_data: dict):
        SynchronizationService.emit_to_user(user_id, 'document_processed', document_data)
