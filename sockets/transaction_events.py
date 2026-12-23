from extensions import socketio
from utils.logger import logger

@socketio.on('ping_sync')
def handle_ping_sync(data):
    logger.info(f"Received sync ping: {data}")
    socketio.emit('pong_sync', {'status': 'alive'})
