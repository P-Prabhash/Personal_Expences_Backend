import os
import joblib
from models.category import Category
from utils.logger import logger

class ClassificationService:
    _model = None
    _vectorizer = None

    @classmethod
    def load_model(cls, app_root: str):
        """Loads trained Joblib model artifacts if available."""
        model_path = os.path.join(app_root, 'machine_learning', 'saved_models', 'expense_classifier.joblib')
        vectorizer_path = os.path.join(app_root, 'machine_learning', 'saved_models', 'vectorizer.joblib')

        if os.path.exists(model_path) and os.path.exists(vectorizer_path):
            try:
                cls._model = joblib.load(model_path)
                cls._vectorizer = joblib.load(vectorizer_path)
                logger.info("Classification model and vectorizer loaded successfully.")
                return True
            except Exception as e:
                logger.error(f"Failed to load classification model: {str(e)}")
        return False

    @classmethod
    def predict_category(cls, merchant_name: str, description: str = "", product_name: str = "") -> tuple[Category | None, float]:
        text_input = f"{merchant_name or ''} {description or ''} {product_name or ''}".strip().lower()
        if not text_input:
            return None, 0.0

        # Rule-based fallback if ML model is not trained yet or for strong exact keyword matches
        rules = {
            'swiggy': 'Food', 'zomato': 'Food', 'restaurant': 'Food', 'kfc': 'Food', 'mcdonalds': 'Food',
            'starbucks': 'Food', 'dominos': 'Food', 'grocery': 'Food', 'supermarket': 'Food', 'bakery': 'Food',
            'uber': 'Transportation', 'ola': 'Transportation', 'rapido': 'Transportation', 'metro': 'Transportation',
            'fuel': 'Transportation', 'petrol': 'Transportation', 'hpcl': 'Transportation', 'bpcl': 'Transportation',
            'coursera': 'Education', 'udemy': 'Education', 'book': 'Education', 'tuition': 'Education', 'college': 'Education',
            'hospital': 'Healthcare', 'pharmacy': 'Healthcare', 'apollo': 'Healthcare', 'doctor': 'Healthcare', 'medical': 'Healthcare',
            'amazon': 'Shopping', 'flipkart': 'Shopping', 'myntra': 'Shopping', 'zara': 'Shopping', 'clothing': 'Shopping',
            'netflix': 'Entertainment', 'spotify': 'Entertainment', 'cinema': 'Entertainment', 'bookmyshow': 'Entertainment',
            'electricity': 'Utilities', 'bescom': 'Utilities', 'water': 'Utilities', 'wifi': 'Utilities', 'broadband': 'Utilities'
        }

        for keyword, cat_name in rules.items():
            if keyword in text_input:
                cat = Category.query.filter_by(name=cat_name).first()
                if cat:
                    return cat, 0.95

        # ML Model prediction
        if cls._model and cls._vectorizer:
            try:
                X = cls._vectorizer.transform([text_input])
                probs = cls._model.predict_proba(X)[0]
                max_prob = max(probs)
                predicted_cat_name = cls._model.classes_[probs.argmax()]

                cat = Category.query.filter_by(name=predicted_cat_name).first()
                if cat:
                    return cat, float(max_prob)
            except Exception as e:
                logger.error(f"ML classification error: {str(e)}")

        # Default fallback category
        shopping_cat = Category.query.filter_by(name='Shopping').first()
        return shopping_cat, 0.50
