import os
import re
from datetime import timedelta
from dotenv import load_dotenv

basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '.env'))

# Path to CA certificate
CA_CERT_PATH = os.path.join(basedir, 'certificates', 'ca.pem')

def clean_database_url(url: str) -> str:
    """Strips unsupported ssl_mode and ssl-mode query parameters from database URLs."""
    if not url:
        return url
    if url.startswith('mysql://'):
        url = url.replace('mysql://', 'mysql+pymysql://', 1)
    # Remove ssl-mode or ssl_mode parameters
    url = re.sub(r'[\?&]ssl[-_]mode=[^&]*', '', url)
    # Clean up trailing question mark or ampersand
    url = re.sub(r'\?$', '', url)
    return url

class Config:
    APP_ENV = os.getenv('APP_ENV', 'development')
    SECRET_KEY = os.getenv('SECRET_KEY', 'default-secret-key-change-in-production')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'default-jwt-secret-key-change-in-production')

    # Database Configuration
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_PORT = int(os.getenv('DB_PORT', 3306))
    DB_USER = os.getenv('DB_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD', '')
    DB_NAME = os.getenv('DB_NAME', 'personal_finance_db')

    # Database URI Resolution
    DATABASE_URL = os.getenv('DATABASE_URL') or os.getenv('JAWSDB_URL') or os.getenv('CLEARDB_DATABASE_URL')
    if DATABASE_URL:
        SQLALCHEMY_DATABASE_URI = clean_database_url(DATABASE_URL)
    else:
        SQLALCHEMY_DATABASE_URI = (
            f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
        )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Engine Options with ssl_ca, ssl_verify_cert, ssl_verify_identity
    connect_args = {}
    if os.path.exists(CA_CERT_PATH):
        connect_args = {
            'ssl_ca': CA_CERT_PATH,
            'ssl_verify_cert': True,
            'ssl_verify_identity': True
        }

    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_size': 10,
        'pool_recycle': 3600,
        'pool_pre_ping': True,
        'connect_args': connect_args
    }

    # JWT Configuration
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(seconds=int(os.getenv('JWT_ACCESS_TOKEN_EXPIRES', 3600)))
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(seconds=int(os.getenv('JWT_REFRESH_TOKEN_EXPIRES', 604800)))
    JWT_BLACKLIST_ENABLED = True
    JWT_BLACKLIST_TOKEN_CHECKS = ['access', 'refresh']

    # File Upload & Storage Configuration
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_UPLOAD_SIZE_MB', 20)) * 1024 * 1024
    STORAGE_FOLDER = os.path.join(basedir, 'storage')
    BANK_STATEMENTS_FOLDER = os.path.join(STORAGE_FOLDER, 'bank_statements')
    TRANSACTION_PDFS_FOLDER = os.path.join(STORAGE_FOLDER, 'transaction_pdfs')
    RECEIPTS_FOLDER = os.path.join(STORAGE_FOLDER, 'receipts')
    REPORTS_FOLDER = os.path.join(STORAGE_FOLDER, 'generated_reports')

    # Defaults & Regional
    DEFAULT_CURRENCY = os.getenv('DEFAULT_CURRENCY', 'INR')
    APP_TIMEZONE = os.getenv('APP_TIMEZONE', 'Asia/Kolkata')

    # External APIs & Machine Learning
    TESSERACT_CMD = os.getenv('TESSERACT_CMD', '')
    SPACY_MODEL = os.getenv('SPACY_MODEL', 'en_core_web_sm')
    PRODUCT_API_ENABLED = os.getenv('PRODUCT_API_ENABLED', 'true').lower() == 'true'
    PRODUCT_API_TIMEOUT = int(os.getenv('PRODUCT_API_TIMEOUT', 10))
    BUDGET_WARNING_THRESHOLD = float(os.getenv('BUDGET_WARNING_THRESHOLD', 80.0))
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

class DevelopmentConfig(Config):
    DEBUG = True

class TestingConfig(Config):
    TESTING = True
    DB_NAME = 'test_personal_finance_db'
    SQLALCHEMY_DATABASE_URI = os.getenv('TEST_DATABASE_URL', 'sqlite:///:memory:')
    SQLALCHEMY_ENGINE_OPTIONS = {}

class ProductionConfig(Config):
    DEBUG = False

config_by_name = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
}
