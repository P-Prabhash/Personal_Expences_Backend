from extensions import db
from models.user import User

class UserRepository:
    @staticmethod
    def get_by_id(user_id: int) -> User | None:
        return User.query.get(user_id)

    @staticmethod
    def get_by_email(email: str) -> User | None:
        return User.query.filter_by(email=email.strip().lower()).first()

    @staticmethod
    def create_user(full_name: str, email: str, password_hash: str, currency: str = 'INR') -> User:
        user = User(
            full_name=full_name.strip(),
            email=email.strip().lower(),
            password_hash=password_hash,
            currency=currency
        )
        db.session.add(user)
        db.session.commit()
        return user

    @staticmethod
    def update_user(user: User) -> User:
        db.session.commit()
        return user
