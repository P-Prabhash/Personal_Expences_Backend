# Local Development Setup Guide

## Prerequisites
- Python 3.11 or 3.12 installed
- MySQL Server 8.0+ running locally or on network
- Tesseract OCR installed (Optional for OCR scanning feature)

## Setup Steps

### 1. Create Virtual Environment
```bash
cd Finance_Backend
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Environment Configuration
Copy `.env.example` to `.env` and fill in your MySQL database credentials:
```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=personal_finance_db
```

### 4. Train ML Models
```bash
python machine_learning/training/train_classifier.py
python machine_learning/training/train_predictor.py
```

### 5. Start Backend Server
```bash
python app.py
```
The backend automatically creates the `personal_finance_db` database, seeds default categories, creates storage directories, and starts listening at `http://localhost:5000`.
