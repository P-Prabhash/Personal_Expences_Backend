from flask import Blueprint
from flask_jwt_extended import jwt_required
from controllers.auth_controller import AuthController

profile_bp = Blueprint('profile', __name__, url_prefix='/profile')

@profile_bp.route('', methods=['GET'])
@jwt_required()
def get_profile():
    return AuthController.get_profile()

@profile_bp.route('', methods=['PUT'])
@jwt_required()
def update_profile():
    return AuthController.update_profile()
