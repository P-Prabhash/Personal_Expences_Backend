from flask import request
from flask_jwt_extended import get_jwt_identity, get_jwt, create_access_token, verify_jwt_in_request
from services.auth_service import AuthService
from utils.response_utils import success_response, error_response

class AuthController:
    @staticmethod
    def register():
        data = request.validated_data
        result, err = AuthService.register_user(
            full_name=data['full_name'],
            email=data['email'],
            password=data['password'],
            currency=data.get('currency', 'INR')
        )
        if err:
            return error_response(message=err, status_code=409)
        return success_response(data=result, message="User registered successfully", status_code=201)

    @staticmethod
    def login():
        data = request.validated_data
        result, err = AuthService.login_user(
            email=data['email'],
            password=data['password']
        )
        if err:
            return error_response(message=err, status_code=401)
        return success_response(data=result, message="Login successful", status_code=200)

    @staticmethod
    def refresh():
        current_user_id = int(get_jwt_identity())
        new_token = create_access_token(identity=str(current_user_id))
        return success_response(data={"access_token": new_token}, message="Access token refreshed", status_code=200)

    @staticmethod
    def logout():
        try:
            verify_jwt_in_request(optional=True)
            jwt_payload = get_jwt()
            identity = get_jwt_identity()
            if identity and jwt_payload:
                AuthService.logout_user(int(identity), jwt_payload)
        except Exception:
            pass
        return success_response(message="Logged out successfully", status_code=200)

    @staticmethod
    def get_profile():
        user_id = int(get_jwt_identity())
        profile, err = AuthService.get_profile(user_id)
        if err:
            return error_response(message=err, status_code=404)
        return success_response(data=profile, status_code=200)

    @staticmethod
    def update_profile():
        user_id = int(get_jwt_identity())
        data = request.validated_data
        profile, err = AuthService.update_profile(
            user_id=user_id,
            full_name=data.get('full_name'),
            currency=data.get('currency')
        )
        if err:
            return error_response(message=err, status_code=400)
        return success_response(data=profile, message="Profile updated successfully", status_code=200)

    @staticmethod
    def change_password():
        user_id = int(get_jwt_identity())
        data = request.validated_data
        success, err = AuthService.change_password(
            user_id=user_id,
            current_password=data['current_password'],
            new_password=data['new_password']
        )
        if err:
            return error_response(message=err, status_code=400)
        return success_response(message="Password changed successfully", status_code=200)
