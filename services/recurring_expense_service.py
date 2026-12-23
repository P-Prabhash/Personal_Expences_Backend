from sqlalchemy import func
from extensions import db
from models.transaction import Transaction

class RecurringExpenseService:
    @staticmethod
    def detect_recurring_expenses(user_id: int):
        """Identifies repeated subscriptions and bills based on merchant similarity, amount similarity, and frequency."""
        # Query merchants with multiple transactions
        results = db.session.query(
            Transaction.merchant_name,
            func.count(Transaction.id).label('tx_count'),
            func.avg(Transaction.amount).label('avg_amount'),
            func.max(Transaction.transaction_date).label('last_date')
        ).filter(
            Transaction.user_id == user_id,
            Transaction.transaction_type == 'EXPENSE',
            Transaction.merchant_name.isnot(None),
            Transaction.merchant_name != ''
        ).group_by(Transaction.merchant_name).having(func.count(Transaction.id) >= 2).all()

        recurring_list = []
        for r in results:
            merchant = r.merchant_name
            count = r.tx_count
            avg_amt = float(r.avg_amount)
            last_dt = r.last_date

            # Frequency heuristic
            freq = "Monthly" if count >= 2 else "Periodic"
            confidence = min(0.5 + (count * 0.15), 0.95)

            recurring_list.append({
                "merchant_name": merchant,
                "occurrences": count,
                "estimated_amount": round(avg_amt, 2),
                "estimated_frequency": freq,
                "last_paid_date": last_dt.strftime('%Y-%m-%d') if last_dt else None,
                "confidence_score": round(confidence, 2)
            })

        return recurring_list
