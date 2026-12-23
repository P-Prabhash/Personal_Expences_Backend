from extensions import db
from models.category import Category
from utils.constants import DEFAULT_EXPENSE_CATEGORIES, DEFAULT_INCOME_CATEGORIES, TRANSACTION_TYPE_EXPENSE, TRANSACTION_TYPE_INCOME
from utils.logger import logger

def seed_default_categories():
    """Seeds default expense and income categories if they do not exist."""
    count = 0
    # Expense categories
    for cat in DEFAULT_EXPENSE_CATEGORIES:
        existing = Category.query.filter_by(name=cat['name']).first()
        if not existing:
            new_cat = Category(
                name=cat['name'],
                transaction_type=TRANSACTION_TYPE_EXPENSE,
                icon=cat['icon'],
                color=cat['color']
            )
            db.session.add(new_cat)
            count += 1

    # Income categories
    for cat in DEFAULT_INCOME_CATEGORIES:
        existing = Category.query.filter_by(name=cat['name']).first()
        if not existing:
            new_cat = Category(
                name=cat['name'],
                transaction_type=TRANSACTION_TYPE_INCOME,
                icon=cat['icon'],
                color=cat['color']
            )
            db.session.add(new_cat)
            count += 1

    if count > 0:
        db.session.commit()
        logger.info(f"Seeded {count} default categories.")
    else:
        logger.info("Default categories already exist.")
