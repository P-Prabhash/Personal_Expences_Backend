from functools import wraps
from extensions import jwt
from models.revoked_token import RevokedToken
from models.user import User
from utils.response_utils import error_response

def setup_jwt_callbacks(app):
    @jwt.unauthorized_loader
    def unauthorized_callback(callback):
        return error_response(message="Missing Authorization Header or Token", status_code=401)

    @jwt.invalid_token_loader
    def invalid_token_callback(callback):
        return error_response(message="Invalid or corrupt JWT token", status_code=401)

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return error_response(message="JWT token has expired", status_code=401)

    @jwt.revoked_token_loader
    def revoked_token_callback(jwt_header, jwt_payload):
        return error_response(message="JWT token has been revoked", status_code=401)

    @jwt.token_in_blocklist_loader
    def check_if_token_revoked(jwt_header, jwt_payload):
        jti = jwt_payload.get('jti')
        if not jti:
            return False
        token = RevokedToken.query.filter_by(token_identifier=jti).first()
        return token is not None

def jwt_required_custom():
    from flask_jwt_extended import jwt_required
    return jwt_required()
