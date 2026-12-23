from extensions import socketio

@socketio.on('ack_notification')
def handle_notification_ack(data):
    pass
