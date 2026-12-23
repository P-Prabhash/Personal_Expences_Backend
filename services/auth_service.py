from datetime import datetime, timezone
from flask_jwt_extended import create_access_token, create_refresh_token, get_jwt
from extensions import db
from models.user import User
from models.revoked_token import RevokedToken
from repositories.user_repository import UserRepository
from utils.password_utils import hash_password, verify_password

class AuthService:
    @staticmethod
    def register_user(full_name: str, email: str, password: str, currency: str = 'INR'):
        existing = UserRepository.get_by_email(email)
        if existing:
            return None, "Email address is already registered."

        pwd_hash = hash_password(password)
        user = UserRepository.create_user(
            full_name=full_name,
            email=email,
            password_hash=pwd_hash,
            currency=currency
        )
        access_token = create_access_token(identity=str(user.id))
        refresh_token = create_refresh_token(identity=str(user.id))

        return {
            "user": user.to_dict(),
            "access_token": access_token,
            "refresh_token": refresh_token
        }, None

    @staticmethod
    def login_user(email: str, password: str):
        user = UserRepository.get_by_email(email)
        if not user or not verify_password(password, user.password_hash):
            return None, "Invalid email or password."

        if not user.is_active:
            return None, "Account is disabled."

        access_token = create_access_token(identity=str(user.id))
        refresh_token = create_refresh_token(identity=str(user.id))

        return {
            "user": user.to_dict(),
            "access_token": access_token,
            "refresh_token": refresh_token
        }, None

    @staticmethod
    def logout_user(user_id: int, jwt_payload: dict):
        if not jwt_payload:
            return True
        jti = jwt_payload.get('jti')
        if not jti:
            return True

        existing = RevokedToken.query.filter_by(token_identifier=jti).first()
        if existing:
            return True

        exp = jwt_payload.get('exp')
        expires_at = datetime.fromtimestamp(exp, tz=timezone.utc) if exp else datetime.now(timezone.utc)

        revoked_token = RevokedToken(
            user_id=user_id,
            token_identifier=jti,
            expires_at=expires_at
        )
        db.session.add(revoked_token)
        db.session.commit()
        return True

    @staticmethod
    def get_profile(user_id: int):
        user = UserRepository.get_by_id(user_id)
        if not user:
            return None, "User not found."
        return user.to_dict(), None

    @staticmethod
    def update_profile(user_id: int, full_name: str = None, currency: str = None):
        user = UserRepository.get_by_id(user_id)
        if not user:
            return None, "User not found."
        if full_name:
            user.full_name = full_name.strip()
        if currency:
            user.currency = currency.strip()
        user = UserRepository.update_user(user)
        return user.to_dict(), None

    @staticmethod
    def change_password(user_id: int, current_password: str, new_password: str):
        user = UserRepository.get_by_id(user_id)
        if not user:
            return None, "User not found."
        if not verify_password(current_password, user.password_hash):
            return None, "Current password is incorrect."
        user.password_hash = hash_password(new_password)
        UserRepository.update_user(user)
        return True, None
