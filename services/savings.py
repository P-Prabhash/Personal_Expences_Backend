from datetime import date, datetime
from decimal import Decimal, ROUND_CEILING
import re
from extensions import db
from models.savings import Goal, Contribution
from services.financial_math import shift, ZERO
from utils.date_utils import get_current_time

CATEGORIES = ('Laptop', 'Mobile', 'Education', 'Vehicle', 'Emergency Fund', 'Travel', 'Home', 'Other')


def money(value):
    if not re.fullmatch(r'\d{1,12}(?:\.\d{1,2})?', str(value)):
        raise ValueError('Enter a non-negative amount with at most two decimal places.')
    return Decimal(str(value))


def fields(data):
    name = data.get('name')
    description = data.get('description', '')
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 100:
        raise ValueError('Enter a goal name up to 100 characters.')
    if not isinstance(description, str) or len(description) > 500:
        raise ValueError('Description must be at most 500 characters.')
    if data.get('category') not in CATEGORIES or data.get('priority') not in ('Low', 'Medium', 'High'):
        raise ValueError('Select a category and priority.')
    try:
        start = date.fromisoformat(data.get('start'))
        deadline = date.fromisoformat(data.get('deadline'))
    except (TypeError, ValueError):
        raise ValueError('Enter valid start and completion dates.')
    target = money(data.get('target'))
    if not target or deadline <= start or start.year < 1900 or deadline.year > 2200:
        raise ValueError('Target must be positive and completion must follow the start date.')
    return dict(name=name.strip(), description=description.strip(), category=data['category'],
                priority=data['priority'], target=target, monthly=money(data.get('monthly')),
                start=start, deadline=deadline)


def saved(goal):
    return sum((c.amount for c in goal.contributions), ZERO)


def describe(goal):
    today = get_current_time().date()
    amount = saved(goal)
    remaining = goal.target - amount
    months = int((remaining / goal.monthly).to_integral_value(rounding=ROUND_CEILING)) if goal.monthly else None
    base = max(today, goal.start)
    estimate = shift(base, months) if months and months < (9999-base.year)*12 else None
    return dict(id=goal.id, name=goal.name, category=goal.category, priority=goal.priority,
                description=goal.description, target=goal.target, monthly=goal.monthly,
                start=goal.start.isoformat(), deadline=goal.deadline.isoformat(),
                saved=amount, remaining=remaining, progress=amount * 100 / goal.target,
                months=months if remaining else 0, estimate=estimate.isoformat() if estimate else None,
                status='Completed' if not remaining else 'Overdue' if today > goal.deadline else
                'Planned' if today < goal.start else 'Active')


def active_goals(uid):
    return Goal.query.filter_by(user_id=uid, archived_at=None).order_by(Goal.id.desc()).all()


def summary(uid):
    items = [describe(g) for g in active_goals(uid)]
    completed = sum(i['status'] == 'Completed' for i in items)
    return dict(items=items, completed=completed, active=len(items)-completed,
                **{key: sum((i[key] for i in items), ZERO) for key in ('target', 'saved', 'remaining')})


def create(uid, data):
    goal = Goal(user_id=uid, **fields(data))
    initial = money(data.get('initial', 0))
    if initial > goal.target:
        raise ValueError('Initial savings exceed the target.')
    if initial:
        goal.contributions.append(Contribution(amount=initial, request_id='initial'))
    db.session.add(goal)
    return goal


def amend(goal, data):
    values = fields(data)
    if values['target'] < saved(goal):
        raise ValueError('Target cannot be less than existing savings.')
    for key, value in values.items():
        setattr(goal, key, value)


def contribute(goal, data):
    key = data.get('request_id')
    if not isinstance(key, str) or not re.fullmatch('[a-zA-Z0-9_-]{12,64}', key):
        raise ValueError('A unique contribution request ID is required.')
    amount = money(data.get('amount'))
    existing = next((c for c in goal.contributions if c.request_id == key), None)
    if existing:
        if existing.amount != amount:
            raise ValueError('This request ID was already used.')
        return False
    if not amount or saved(goal) + amount > goal.target:
        raise ValueError('Enter a positive amount within the remaining target.')
    goal.contributions.append(Contribution(amount=amount, request_id=key))
    goal.updated_at = datetime.utcnow()
    return True
