import pytest
import os
from flask_jwt_extended import create_access_token
from app import create_app
from extensions import db
from models.user import User
from models.category import Category
from utils.password_utils import hash_password

@pytest.fixture(scope='module')
def app():
    os.environ['APP_ENV'] = 'testing'
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        from database.seed_categories import seed_default_categories
        from database.import_products import seed_initial_products
        seed_default_categories()
        seed_initial_products()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def auth_headers(app):
    with app.app_context():
        user = User.query.filter_by(email="testuser@example.com").first()
        if not user:
            user = User(
                full_name="Test User",
                email="testuser@example.com",
                password_hash=hash_password("password123"),
                currency="INR"
            )
            db.session.add(user)
            db.session.commit()

        token = create_access_token(identity=str(user.id))
        return {"Authorization": f"Bearer {token}"}
