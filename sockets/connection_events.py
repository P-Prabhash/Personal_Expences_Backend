from flask import request
from flask_socketio import join_room, leave_room, disconnect
from flask_jwt_extended import decode_token
from extensions import socketio
from utils.logger import logger

@socketio.on('connect')
def handle_connect(auth):
    try:
        token = auth.get('token') if auth else request.args.get('token')
        if not token:
            logger.warning("Socket connection rejected: No JWT token provided.")
            disconnect()
            return False

        # Remove 'Bearer ' prefix if present
        if token.startswith('Bearer '):
            token = token[7:]

        decoded = decode_token(token)
        user_id = decoded.get('sub')
        if not user_id:
            logger.warning("Socket connection rejected: Invalid user identity in token.")
            disconnect()
            return False

        room_name = f"user_{user_id}"
        join_room(room_name)
        logger.info(f"Socket connected: User {user_id} joined room '{room_name}'.")
        socketio.emit('connected_status', {'status': 'connected', 'user_id': user_id}, room=request.sid)
        return True
    except Exception as e:
        logger.error(f"Socket authentication failed: {str(e)}")
        disconnect()
        return False

@socketio.on('disconnect')
def handle_disconnect():
    logger.info("Socket client disconnected.")
