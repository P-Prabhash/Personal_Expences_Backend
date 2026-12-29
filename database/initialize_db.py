import os
import pymysql
import pytesseract
from urllib.parse import urlparse
from flask import Flask
from extensions import db
from database.seed_categories import seed_default_categories
from database.import_products import seed_initial_products
from utils.logger import logger

def ensure_database_exists(config_obj):
    """Creates the MySQL database if it does not already exist."""
    db_host = config_obj.get('DB_HOST', 'localhost') if hasattr(config_obj, 'get') else getattr(config_obj, 'DB_HOST', 'localhost')
    db_port = int(config_obj.get('DB_PORT', 3306)) if hasattr(config_obj, 'get') else int(getattr(config_obj, 'DB_PORT', 3306))
    db_user = config_obj.get('DB_USER', 'root') if hasattr(config_obj, 'get') else getattr(config_obj, 'DB_USER', 'root')
    db_password = config_obj.get('DB_PASSWORD', '') if hasattr(config_obj, 'get') else getattr(config_obj, 'DB_PASSWORD', '')

    # Parse DB_NAME from SQLALCHEMY_DATABASE_URI if available to handle test_personal_finance_db or cloud DB URIs
    db_uri = config_obj.get('SQLALCHEMY_DATABASE_URI', '') if hasattr(config_obj, 'get') else getattr(config_obj, 'SQLALCHEMY_DATABASE_URI', '')
    db_name = config_obj.get('DB_NAME', 'personal_finance_db') if hasattr(config_obj, 'get') else getattr(config_obj, 'DB_NAME', 'personal_finance_db')

    if db_uri and '/' in db_uri:
        parsed_name = db_uri.rsplit('/', 1)[-1].split('?')[0]
        if parsed_name:
            db_name = parsed_name

    # SSL CA certificate check
    ca_cert_path = os.path.abspath(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'certificates', 'ca.pem'))
    ssl_kwargs = {}
    if os.path.exists(ca_cert_path):
        ssl_kwargs = {
            'ssl_ca': ca_cert_path,
            'ssl_verify_cert': True,
            'ssl_verify_identity': True
        }

    try:
        conn = pymysql.connect(
            host=db_host,
            port=db_port,
            user=db_user,
            password=db_password,
            autocommit=True,
            **ssl_kwargs
        )
        with conn.cursor() as cursor:
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
        conn.close()
        logger.info(f"Database '{db_name}' checked/created successfully.")
        return True
    except Exception as e:
        logger.info(f"Database check notice for '{db_name}': {str(e)}")
        return False

def initialize_backend(app: Flask):
    """Performs full startup initialization, checks dependencies, creates directories and tables."""
    with app.app_context():
        # 1. Create storage directories
        storage_dirs = [
            app.config['STORAGE_FOLDER'],
            app.config['BANK_STATEMENTS_FOLDER'],
            app.config['TRANSACTION_PDFS_FOLDER'],
            app.config['RECEIPTS_FOLDER'],
            app.config['REPORTS_FOLDER'],
            os.path.join(app.root_path, 'logs'),
            os.path.join(app.root_path, 'machine_learning', 'saved_models'),
            os.path.join(app.root_path, 'machine_learning', 'datasets'),
        ]
        for d in storage_dirs:
            os.makedirs(d, exist_ok=True)
        logger.info("Storage directories initialized.")

        # 2. Database existence & table creation
        if not app.testing:
            ensure_database_exists(app.config)
        try:
            db.create_all()
            logger.info("Database tables initialized.")
            seed_default_categories()
            seed_initial_products()
        except Exception as e:
            logger.error(f"Database table creation failed: {str(e)}")

        # 3. Check OCR availability
        tesseract_available = False
        try:
            if app.config.get('TESSERACT_CMD'):
                pytesseract.pytesseract.tesseract_cmd = app.config['TESSERACT_CMD']
            version = pytesseract.get_tesseract_version()
            tesseract_available = True
            logger.info(f"OCR Engine (Tesseract) active. Version: {version}")
        except Exception:
            logger.warning("OCR Engine (Tesseract) is not detected or not configured in environment. OCR features will use fallback parsing.")

        # 4. Check ML models
        model_path = os.path.join(app.root_path, 'machine_learning', 'saved_models', 'expense_classifier.joblib')
        ml_available = os.path.exists(model_path)
        logger.info(f"ML Classifier Status: {'Ready (' + model_path + ')' if ml_available else 'Not Trained Yet'}")

        # Summary
        logger.info("==================================================")
        logger.info("       FINANCE BACKEND INITIALIZATION COMPLETE    ")
        logger.info(f"  App Env        : {app.config['APP_ENV']}")
        logger.info(f"  Database Host  : {app.config.get('DB_HOST')}:{app.config.get('DB_PORT')}")
        logger.info(f"  Database Name  : {app.config.get('DB_NAME')}")
        logger.info(f"  OCR Status     : {'Available' if tesseract_available else 'Unavailable'}")
        logger.info(f"  ML Model Status: {'Trained & Ready' if ml_available else 'Untrained (Fallback Active)'}")
        logger.info("==================================================")
