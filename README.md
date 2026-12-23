# Mobile-Web Integrated Personal Finance Management Backend

A complete, modular, secure, and efficient backend API built using Python Flask, SQLAlchemy, PyMySQL, and MySQL for an AI-powered personal finance management system.

## Key Features

- **JWT Authentication & Token Revocation:** Secure user registration, login, profile management, and token blacklisting.
- **Financial Transaction Management:** Full Income and Expense tracking with filters, categories, and payment modes.
- **Real-Time Barcode Scanning Integration:** Barcode lookup against user catalog, trusted shared catalog, and Open Food Facts API, plus verified purchase price logging.
- **Intelligent Document Extraction:** PDF statement parsing (PyMuPDF), scanned receipt OCR (OpenCV + Tesseract), spaCy NLP entity extraction, and duplicate detection.
- **AI-Based Expense Classification:** Supervised multi-class machine learning (TF-IDF + Logistic Regression) for automatic expense category prediction.
- **Expense Forecasting:** Time-series and linear regression trend forecasting for next-month spending prediction.
- **Adaptive Budget Management:** Category budget targets, customizable alert thresholds (80%/100%), and budget utilization tracking.
- **Chart-Based Analytics:** Aggregated API responses formatted for Flutter `fl_chart` integration (bar charts, pie charts, line charts, spending trends).
- **NLP Financial Chatbot:** Natural language financial assistant answering user queries directly from database financial records.
- **Real-Time Synchronization:** Socket.IO private user room broadcasting for instant sync across Flutter Mobile and Web apps.
- **PDF Financial Reports:** Automated downloadable monthly summary PDF report generation using ReportLab.
- **Render Production Ready:** Configured with Gunicorn gthread workers, Python 3.11 pinning, Dockerfile support for OCR, and dynamic environment variables.

## Local Installation and Execution

1. Clone or navigate to the backend directory:
   ```bash
   cd Finance_Backend
   ```
2. Create and activate a Python virtual environment:
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   ```
3. Install required packages:
   ```bash
   pip install -r requirements.txt
   ```
4. Copy environment template and configure MySQL credentials:
   ```bash
   cp .env.example .env
   ```
5. Train Machine Learning Models:
   ```bash
   python machine_learning/training/train_classifier.py
   python machine_learning/training/train_predictor.py
   ```
6. Run the Flask application:
   ```bash
   python app.py
   ```
   The application will start at `http://localhost:5000`.

## Render Cloud Deployment

### Method 1: Native Python Web Service
- **Runtime:** Python
- **Python Version:** `3.11.11` (configured via `.python-version`)
- **Build Command:** `pip install --upgrade pip setuptools wheel && pip install -r requirements.txt && python -m spacy download en_core_web_sm`
- **Start Command:** `gunicorn --worker-class gthread --workers 1 --threads 8 --bind 0.0.0.0:$PORT app:app`
- **Health Check Path:** `/api/v1/health`

### Method 2: Docker Web Service (Recommended for Tesseract OCR Support)
- **Runtime:** Docker (uses root `Dockerfile`)
- Builds a Linux container with `tesseract-ocr`, `libgl1-mesa-glx`, Python 3.11, and pre-compiled dependencies.

## API Documentation & OpenAPI
- Interactive API Documentation: `http://localhost:5000/api/v1/docs`
- Markdown & Postman Documentation: `documentation/API_DOCUMENTATION.md` & `documentation/postman_collection.json`
