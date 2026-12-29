from datetime import datetime
from extensions import db


class Goal(db.Model):
    __tablename__ = 'savings_goals'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(32), nullable=False)
    target = db.Column(db.Numeric(14, 2), nullable=False)
    monthly = db.Column(db.Numeric(14, 2), nullable=False)
    start = db.Column(db.Date, nullable=False)
    deadline = db.Column(db.Date, nullable=False)
    priority = db.Column(db.String(12), nullable=False)
    description = db.Column(db.String(500), nullable=False, default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    archived_at = db.Column(db.DateTime)
    contributions = db.relationship('Contribution', lazy='selectin', order_by='Contribution.id')


class Contribution(db.Model):
    __tablename__ = 'savings_contributions'
    id = db.Column(db.Integer, primary_key=True)
    goal_id = db.Column(db.Integer, db.ForeignKey('savings_goals.id'), nullable=False, index=True)
    amount = db.Column(db.Numeric(14, 2), nullable=False)
    request_id = db.Column(db.String(64), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    __table_args__ = (db.UniqueConstraint('goal_id', 'request_id', name='uq_goal_request'),)
