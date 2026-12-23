from extensions import socketio

@socketio.on('request_dashboard_refresh')
def handle_dashboard_refresh(data):
    # Triggers dashboard refresh event back to the client
    socketio.emit('dashboard_updated', {'reason': 'client_requested'}, room=data.get('room'))
