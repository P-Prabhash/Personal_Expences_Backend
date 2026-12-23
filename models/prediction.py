from datetime import datetime
from extensions import db

class Prediction(db.Model):
    __tablename__ = 'predictions'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    prediction_month = db.Column(db.Integer, nullable=False)  # 1 to 12
    prediction_year = db.Column(db.Integer, nullable=False)   # e.g., 2025
    predicted_amount = db.Column(db.Numeric(12, 2), nullable=False)
    model_name = db.Column(db.String(50), default='RandomForestRegressor', nullable=False)
    model_version = db.Column(db.String(20), default='v1.0', nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'prediction_month': self.prediction_month,
            'prediction_year': self.prediction_year,
            'predicted_amount': float(self.predicted_amount),
            'model_name': self.model_name,
            'model_version': self.model_version,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
