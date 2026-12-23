from flask import Blueprint, jsonify
from extensions import db
from utils.response_utils import success_response, error_response

health_bp = Blueprint('health', __name__)

@health_bp.route('/health', methods=['GET'])
def health_check():
    return success_response(data={"status": "healthy", "service": "Finance_Backend"}, message="Service is healthy")

@health_bp.route('/readiness', methods=['GET'])
def readiness_check():
    try:
        db.session.execute(db.text('SELECT 1'))
        return success_response(data={"database": "connected"}, message="Backend ready")
    except Exception as e:
        return error_response(message=f"Database connection failed: {str(e)}", status_code=503)

@health_bp.route('/docs', methods=['GET'])
def get_swagger_docs():
    return jsonify({
        "openapi": "3.0.0",
        "info": {
            "title": "Personal Finance Management API",
            "version": "1.0.0",
            "description": "API documentation for Mobile-Web Integrated Personal Finance System"
        },
        "servers": [{"url": "/api/v1"}]
    })
