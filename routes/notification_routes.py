from flask import Blueprint
from flask_jwt_extended import jwt_required, get_jwt_identity
from services.notification_service import NotificationService
from utils.response_utils import success_response, error_response

notification_bp = Blueprint('notification', __name__, url_prefix='/notifications')

@notification_bp.route('', methods=['GET'])
@jwt_required()
def get_notifications():
    user_id = int(get_jwt_identity())
    notifs = NotificationService.get_user_notifications(user_id)
    return success_response(data=[n.to_dict() for n in notifs], status_code=200)

@notification_bp.route('/<int:id>/read', methods=['PUT'])
@jwt_required()
def mark_read(id):
    user_id = int(get_jwt_identity())
    notif = NotificationService.mark_as_read(id, user_id)
    if not notif:
        return error_response(message="Notification not found", status_code=404)
    return success_response(data=notif, message="Notification marked as read", status_code=200)

@notification_bp.route('/read-all', methods=['PUT'])
@jwt_required()
def mark_all_read():
    user_id = int(get_jwt_identity())
    NotificationService.mark_all_as_read(user_id)
    return success_response(message="All notifications marked as read", status_code=200)
