import os
from flask import Flask
from flask_cors import CORS
from config import config_by_name
from extensions import db, migrate, jwt, socketio
from database.initialize_db import initialize_backend
from middleware.error_handler import register_error_handlers
from middleware.auth_middleware import setup_jwt_callbacks
from services.classification_service import ClassificationService
from routes import (
    health_bp,
    auth_bp,
    dashboard_bp,
    transaction_bp,
    category_bp,
    product_bp,
    barcode_bp,
    document_bp,
    analytics_bp,
    budget_bp,
    prediction_bp,
    chatbot_bp,
    notification_bp,
    report_bp,
    profile_bp,
)

def create_app(config_name=None):
    if config_name is None:
        config_name = os.getenv('APP_ENV', 'development')

    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    # CORS initialization
    cors_origins = app.config.get('CORS_ORIGINS', '*')
    if isinstance(cors_origins, str) and ',' in cors_origins:
        cors_origins = [origin.strip() for origin in cors_origins.split(',')]
    CORS(app, resources={r"/api/*": {"origins": cors_origins}}, supports_credentials=True)

    # Extension initializations
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    setup_jwt_callbacks(app)
    # Register decorators before init_app so every app instance gets the handlers.
    import sockets  # noqa: F401
    socketio.init_app(app, cors_allowed_origins="*")

    # Register Error Handlers
    register_error_handlers(app)

    # Register Blueprints with /api/v1 prefix
    from routes.planner import planner
    api_prefix = '/api/v1'
    app.register_blueprint(planner, url_prefix=api_prefix)
    app.register_blueprint(health_bp, url_prefix=api_prefix)
    app.register_blueprint(auth_bp, url_prefix=f'{api_prefix}/auth')
    app.register_blueprint(dashboard_bp, url_prefix=f'{api_prefix}/dashboard')
    app.register_blueprint(transaction_bp, url_prefix=api_prefix)
    app.register_blueprint(category_bp, url_prefix=api_prefix)
    app.register_blueprint(product_bp, url_prefix=f'{api_prefix}/products')
    app.register_blueprint(barcode_bp, url_prefix=f'{api_prefix}/barcode')
    app.register_blueprint(document_bp, url_prefix=f'{api_prefix}/documents')
    app.register_blueprint(analytics_bp, url_prefix=f'{api_prefix}/analytics')
    app.register_blueprint(budget_bp, url_prefix=f'{api_prefix}/budgets')
    app.register_blueprint(prediction_bp, url_prefix=f'{api_prefix}/predictions')
    app.register_blueprint(chatbot_bp, url_prefix=f'{api_prefix}/chatbot')
    app.register_blueprint(notification_bp, url_prefix=f'{api_prefix}/notifications')
    app.register_blueprint(report_bp, url_prefix=f'{api_prefix}/reports')
    app.register_blueprint(profile_bp, url_prefix=f'{api_prefix}/profile')


    # Run Database & App Initializations
    initialize_backend(app)

    # Load ML models once during startup
    ClassificationService.load_model(app.root_path)

    return app

# WSGI Application Instance for Gunicorn / Render
app = create_app()

if __name__ == '__main__':
    host = os.getenv('HOST', '0.0.0.0')
    port = int(os.getenv('PORT', 5000))
    socketio.run(app, host=host, port=port, debug=app.config['DEBUG'])
