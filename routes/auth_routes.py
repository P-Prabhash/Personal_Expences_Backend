from flask import Blueprint
from flask_jwt_extended import jwt_required
from controllers.auth_controller import AuthController
from middleware.validation_middleware import validate_schema
from middleware.rate_limiter import rate_limit
from schemas.auth_schema import RegisterSchema, LoginSchema, ProfileUpdateSchema, ChangePasswordSchema

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/register', methods=['POST'])
@rate_limit(10)
@validate_schema(RegisterSchema)
def register():
    return AuthController.register()

@auth_bp.route('/login', methods=['POST'])
@rate_limit(15)
@validate_schema(LoginSchema)
def login():
    return AuthController.login()

@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    return AuthController.refresh()

@auth_bp.route('/logout', methods=['POST'])
def logout():
    return AuthController.logout()

@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    return AuthController.get_profile()

@auth_bp.route('/profile', methods=['PUT'])
@jwt_required()
@validate_schema(ProfileUpdateSchema)
def update_profile():
    return AuthController.update_profile()

@auth_bp.route('/change-password', methods=['PUT'])
@jwt_required()
@validate_schema(ChangePasswordSchema)
def change_password():
    return AuthController.change_password()
