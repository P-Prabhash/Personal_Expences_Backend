from services.classification_service import ClassificationService

def test_classification_logic(app):
    with app.app_context():
        cat, conf = ClassificationService.predict_category("Swiggy food order", "dinner pizza")
        assert cat is not None
        assert cat.name == "Food"
