"""Additive, repeatable migration. Run with an existing Flask app context."""
from extensions import db
from models.savings import Goal, Contribution


def upgrade():
    db.metadata.create_all(bind=db.engine, tables=[Goal.__table__, Contribution.__table__], checkfirst=True)
