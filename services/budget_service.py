from decimal import Decimal
from sqlalchemy import extract, func
from extensions import db
from models.budget import Budget
from models.transaction import Transaction
from repositories.budget_repository import BudgetRepository
from services.notification_service import NotificationService
from utils.date_utils import get_current_time

class BudgetService:
    @staticmethod
    def create_or_update_budget(user_id: int, category_id: int, month: int, year: int, budget_amount: float, alert_threshold: float = 80.0):
        if budget_amount <= 0:
            return None, "Budget amount must be greater than zero."

        existing = BudgetRepository.get_budget_by_category_month_year(user_id, category_id, month, year)
        if existing:
            existing.budget_amount = Decimal(str(budget_amount))
            existing.alert_threshold = alert_threshold
            b = BudgetRepository.update(existing)
        else:
            b = Budget(
                user_id=user_id,
                category_id=category_id,
                month=month,
                year=year,
                budget_amount=Decimal(str(budget_amount)),
                alert_threshold=alert_threshold
            )
            b = BudgetRepository.create(b)

        return b.to_dict(), None

    @staticmethod
    def get_budget_utilization(user_id: int, month: int = None, year: int = None):
        now = get_current_time()
        m = month or now.month
        y = year or now.year

        budgets = BudgetRepository.get_user_budgets_for_month(user_id, m, y)
        utilization_list = []

        for b in budgets:
            # Spent in category
            spent = float(db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
                Transaction.user_id == user_id,
                Transaction.category_id == b.category_id,
                Transaction.transaction_type == 'EXPENSE',
                extract('month', Transaction.transaction_date) == m,
                extract('year', Transaction.transaction_date) == y
            ).scalar())

            b_amt = float(b.budget_amount)
            pct = (spent / b_amt * 100.0) if b_amt > 0 else 0.0

            status = "NORMAL"
            if pct >= 100.0:
                status = "EXCEEDED"
            elif pct >= b.alert_threshold:
                status = "WARNING"

            utilization_list.append({
                "budget_id": b.id,
                "category_id": b.category_id,
                "category_name": b.category.name if b.category else "",
                "budget_amount": b_amt,
                "spent_amount": spent,
                "remaining_amount": max(b_amt - spent, 0.0),
                "utilization_percentage": round(pct, 2),
                "alert_threshold": b.alert_threshold,
                "status": status
            })

        return utilization_list

    @staticmethod
    def check_and_notify_budget_alerts(user_id: int, category_id: int, month: int, year: int):
        b = BudgetRepository.get_budget_by_category_month_year(user_id, category_id, month, year)
        if not b:
            return

        spent = float(db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
            Transaction.user_id == user_id,
            Transaction.category_id == category_id,
            Transaction.transaction_type == 'EXPENSE',
            extract('month', Transaction.transaction_date) == month,
            extract('year', Transaction.transaction_date) == year
        ).scalar())

        b_amt = float(b.budget_amount)
        pct = (spent / b_amt * 100.0) if b_amt > 0 else 0.0

        if pct >= 100.0:
            NotificationService.create_notification(
                user_id=user_id,
                notification_type='BUDGET_ALERT',
                title=f"Budget Exceeded: {b.category.name if b.category else 'Category'}",
                message=f"You have spent ₹{spent:.2f} of your ₹{b_amt:.2f} budget ({pct:.1f}%)."
            )
        elif pct >= b.alert_threshold:
            NotificationService.create_notification(
                user_id=user_id,
                notification_type='BUDGET_ALERT',
                title=f"Budget Warning: {b.category.name if b.category else 'Category'}",
                message=f"You have reached {pct:.1f}% of your budget for {b.category.name if b.category else 'Category'}."
            )
