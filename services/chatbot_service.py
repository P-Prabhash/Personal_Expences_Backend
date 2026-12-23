import re
from datetime import datetime
from sqlalchemy import extract, func
from extensions import db
from models.transaction import Transaction
from models.category import Category
from models.budget import Budget
from models.chat_history import ChatHistory
from services.prediction_service import PredictionService
from utils.date_utils import get_current_time

class ChatbotService:
    @staticmethod
    def process_message(user_id: int, user_message: str):
        msg_clean = user_message.strip().lower()
        now = get_current_time()
        m = now.month
        y = now.year

        detected_intent = "GENERAL_QUERY"
        response_text = "I am your personal finance AI assistant. You can ask me about your total spending, income, savings, budget, recurring expenses, or predicted next month expenses."

        # Intent 1: Total Spending / Expense this month
        if any(kw in msg_clean for kw in ['spend', 'spent', 'expense', 'expenses', 'cost']):
            detected_intent = "TOTAL_EXPENSE"

            # Check category specific
            cat_found = None
            categories = Category.query.all()
            for c in categories:
                if c.name.lower() in msg_clean:
                    cat_found = c
                    break

            if cat_found:
                spent = db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
                    Transaction.user_id == user_id,
                    Transaction.category_id == cat_found.id,
                    Transaction.transaction_type == 'EXPENSE',
                    extract('month', Transaction.transaction_date) == m,
                    extract('year', Transaction.transaction_date) == y
                ).scalar()
                response_text = f"You have spent ₹{float(spent):.2f} on {cat_found.name} this month."
            else:
                total_spent = db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
                    Transaction.user_id == user_id,
                    Transaction.transaction_type == 'EXPENSE',
                    extract('month', Transaction.transaction_date) == m,
                    extract('year', Transaction.transaction_date) == y
                ).scalar()
                response_text = f"Your total expenses for this month ({now.strftime('%B %Y')}) are ₹{float(total_spent):.2f}."

        # Intent 2: Total Income
        elif any(kw in msg_clean for kw in ['income', 'earned', 'earning', 'salary']):
            detected_intent = "TOTAL_INCOME"
            total_inc = db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
                Transaction.user_id == user_id,
                Transaction.transaction_type == 'INCOME',
                extract('month', Transaction.transaction_date) == m,
                extract('year', Transaction.transaction_date) == y
            ).scalar()
            response_text = f"Your total income recorded for this month is ₹{float(total_inc):.2f}."

        # Intent 3: Savings
        elif any(kw in msg_clean for kw in ['save', 'saved', 'savings']):
            detected_intent = "SAVINGS"
            total_inc = float(db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
                Transaction.user_id == user_id,
                Transaction.transaction_type == 'INCOME',
                extract('month', Transaction.transaction_date) == m,
                extract('year', Transaction.transaction_date) == y
            ).scalar())

            total_exp = float(db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
                Transaction.user_id == user_id,
                Transaction.transaction_type == 'EXPENSE',
                extract('month', Transaction.transaction_date) == m,
                extract('year', Transaction.transaction_date) == y
            ).scalar())

            savings = total_inc - total_exp
            pct = (savings / total_inc * 100.0) if total_inc > 0 else 0.0
            response_text = f"Your net savings for this month are ₹{savings:.2f} ({pct:.1f}% of total income)."

        # Intent 4: Budget status
        elif any(kw in msg_clean for kw in ['budget', 'remaining']):
            detected_intent = "BUDGET_STATUS"
            total_b = float(db.session.query(func.coalesce(func.sum(Budget.budget_amount), 0)).filter(
                Budget.user_id == user_id,
                Budget.month == m,
                Budget.year == y
            ).scalar())

            total_exp = float(db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
                Transaction.user_id == user_id,
                Transaction.transaction_type == 'EXPENSE',
                extract('month', Transaction.transaction_date) == m,
                extract('year', Transaction.transaction_date) == y
            ).scalar())

            rem = max(total_b - total_exp, 0.0)
            response_text = f"Your total monthly budget is ₹{total_b:.2f}. You have spent ₹{total_exp:.2f}, leaving a remaining budget of ₹{rem:.2f}."

        # Intent 5: Prediction for next month
        elif any(kw in msg_clean for kw in ['predict', 'prediction', 'next month', 'forecast']):
            detected_intent = "EXPENSE_PREDICTION"
            pred_data, _ = PredictionService.generate_expense_forecast(user_id)
            if pred_data and pred_data.get('data_sufficiency'):
                response_text = f"Based on your spending history, your predicted expense for next month ({pred_data['prediction_month']}/{pred_data['prediction_year']}) is ₹{pred_data['predicted_amount']:.2f}."
            else:
                response_text = "I need at least 2 months of historical transaction data to forecast your next month expenses accurately."

        # Save Chat History
        chat_rec = ChatHistory(
            user_id=user_id,
            user_message=user_message,
            assistant_response=response_text,
            detected_intent=detected_intent
        )
        db.session.add(chat_rec)
        db.session.commit()

        return {
            "user_message": user_message,
            "assistant_response": response_text,
            "detected_intent": detected_intent,
            "created_at": chat_rec.created_at.isoformat()
        }

    @staticmethod
    def get_chat_history(user_id: int):
        chats = ChatHistory.query.filter_by(user_id=user_id).order_by(ChatHistory.created_at.asc()).all()
        return [c.to_dict() for c in chats]

    @staticmethod
    def clear_chat_history(user_id: int):
        ChatHistory.query.filter_by(user_id=user_id).delete()
        db.session.commit()
        return True
