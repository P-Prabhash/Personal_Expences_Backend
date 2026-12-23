from extensions import db
from models.notification import Notification
from services.synchronization_service import SynchronizationService

class NotificationService:
    @staticmethod
    def create_notification(user_id: int, notification_type: str, title: str, message: str) -> Notification:
        notif = Notification(
            user_id=user_id,
            notification_type=notification_type,
            title=title,
            message=message
        )
        db.session.add(notif)
        db.session.commit()

        # Real-time Socket.IO emission
        SynchronizationService.emit_to_user(user_id, 'notification_created', notif.to_dict())
        return notif

    @staticmethod
    def get_user_notifications(user_id: int, limit: int = 50):
        return Notification.query.filter_by(user_id=user_id).order_by(Notification.created_at.desc()).limit(limit).all()

    @staticmethod
    def mark_as_read(notification_id: int, user_id: int):
        notif = Notification.query.filter_by(id=notification_id, user_id=user_id).first()
        if notif:
            notif.is_read = True
            db.session.commit()
            return notif.to_dict()
        return None

    @staticmethod
    def mark_all_as_read(user_id: int):
        Notification.query.filter_by(user_id=user_id, is_read=False).update({'is_read': True})
        db.session.commit()
        return True
