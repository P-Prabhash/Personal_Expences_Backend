from flask import Flask
from werkzeug.exceptions import HTTPException
from utils.logger import logger
from utils.response_utils import error_response

def register_error_handlers(app: Flask):

    @app.errorhandler(HTTPException)
    def handle_http_exception(e):
        logger.warning(f"HTTP Exception: {e.code} - {e.description}")
        return error_response(message=e.description, status_code=e.code)

    @app.errorhandler(400)
    def handle_400(e):
        return error_response(message="Bad Request", status_code=400)

    @app.errorhandler(401)
    def handle_401(e):
        return error_response(message="Unauthorized access", status_code=401)

    @app.errorhandler(403)
    def handle_403(e):
        return error_response(message="Access forbidden", status_code=403)

    @app.errorhandler(404)
    def handle_404(e):
        return error_response(message="Requested resource not found", status_code=404)

    @app.errorhandler(413)
    def handle_413(e):
        return error_response(message="File size exceeds maximum upload limit", status_code=413)

    @app.errorhandler(422)
    def handle_422(e):
        return error_response(message="Unprocessable entity validation error", status_code=422)

    @app.errorhandler(429)
    def handle_429(e):
        return error_response(message="Rate limit exceeded", status_code=429)

    @app.errorhandler(Exception)
    def handle_generic_exception(e):
        logger.error(f"Unhandled Internal Error: {str(e)}", exc_info=True)
        return error_response(
            message="Internal server error occurred. Please try again later.",
            status_code=500
        )
