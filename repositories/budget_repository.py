from extensions import db
from models.budget import Budget

class BudgetRepository:
    @staticmethod
    def get_by_id(budget_id: int, user_id: int) -> Budget | None:
        return Budget.query.filter_by(id=budget_id, user_id=user_id).first()

    @staticmethod
    def get_budget_by_category_month_year(user_id: int, category_id: int, month: int, year: int) -> Budget | None:
        return Budget.query.filter_by(
            user_id=user_id,
            category_id=category_id,
            month=month,
            year=year
        ).first()

    @staticmethod
    def get_user_budgets_for_month(user_id: int, month: int, year: int):
        return Budget.query.filter_by(user_id=user_id, month=month, year=year).all()

    @staticmethod
    def create(budget: Budget) -> Budget:
        db.session.add(budget)
        db.session.commit()
        return budget

    @staticmethod
    def update(budget: Budget) -> Budget:
        db.session.commit()
        return budget

    @staticmethod
    def delete(budget: Budget) -> None:
        db.session.delete(budget)
        db.session.commit()
