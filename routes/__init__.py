from routes.health_routes import health_bp
from routes.auth_routes import auth_bp
from routes.dashboard_routes import dashboard_bp
from routes.transaction_routes import transaction_bp
from routes.category_routes import category_bp
from routes.product_routes import product_bp
from routes.barcode_routes import barcode_bp
from routes.document_routes import document_bp
from routes.analytics_routes import analytics_bp
from routes.budget_routes import budget_bp
from routes.prediction_routes import prediction_bp
from routes.chatbot_routes import chatbot_bp
from routes.notification_routes import notification_bp
from routes.report_routes import report_bp
from routes.profile_routes import profile_bp

__all__ = [
    'health_bp',
    'auth_bp',
    'dashboard_bp',
    'transaction_bp',
    'category_bp',
    'product_bp',
    'barcode_bp',
    'document_bp',
    'analytics_bp',
    'budget_bp',
    'prediction_bp',
    'chatbot_bp',
    'notification_bp',
    'report_bp',
    'profile_bp',
]
