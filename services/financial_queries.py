import re
from decimal import Decimal
from models.user import User
from models.category import Category
from extensions import db
from services.financial_analysis import records, categories, totals, budgets, insights
from services.financial_math import shift, change, ZERO
from services.savings import summary
from utils.date_utils import get_current_time


def answer(uid, message):
    today = get_current_time().date()
    first = today.replace(day=1)
    currency = db.session.get(User, uid).currency
    def cash(amount):
        return f'{currency} {amount:,.2f}'

    text = message.casefold()
    if 'goal' in text:
        goals = summary(uid)['items']
        matches = [g for g in goals if g['name'].casefold() in text]
        lines = []
        for goal in matches or goals:
            when = goal['estimate'] or ('completed' if not goal['remaining'] else 'set a monthly contribution')
            lines.append(f"{goal['name']} • {cash(goal['remaining'])} left • {when}")
        return 'GOAL_ESTIMATE', 'Estimate at planned monthly contributions\n' + ('\n'.join(lines) or 'No savings goals yet.')
    if 'recurr' in text or 'subscription' in text:
        items = insights(uid, {'period': 'six'})['recurring']
        return 'PATTERNS', 'Suspected patterns • last six months\n' + ('\n'.join(
            f"{r['name']} • {cash(r['amount'])} • {r['cadence']}" for r in items
            if 'subscription' not in text or r['subscription']) or 'No matching repeated charges detected.')
    if any(key in text for key in ['predict', 'next month', 'forecast']):
        from services.prediction_service import PredictionService
        data, _ = PredictionService.generate_expense_forecast(uid)
        return 'EXPENSE_PREDICTION', ('Estimated next month expenses: ' + cash(data['predicted_amount'])
            if data and data.get('data_sufficiency') else 'Not enough transaction history for a forecast.')
    rows = records(uid, shift(first, -1), today)
    prior = [r for r in rows if r.transaction_date.date() < first]
    current = [r for r in rows if r.transaction_date.date() >= first]
    if any(k in text for k in ('compare', 'versus', 'increase', 'decrease', 'why', ' vs ')):
        a, b = categories(current), categories(prior)
        if not a or not b:
            return 'COMPARISON', 'Expenses are needed in both months for a comparison.'
        now, before = sum(a.values()), sum(b.values())
        deltas = sorted(((a[k]-b[k], k) for k in a.keys() | b.keys()), reverse=now >= before)
        parts = [f'{k} {cash(v)}' for v, k in deltas if v][:3]
        return 'COMPARISON', (f'Month to date {cash(now)} vs last full month {cash(before)} '
                              f'({change(now,before):+}% change). Category changes: ' + (', '.join(parts) or 'none')), [
            {'label': label, 'fraction': float(value/max(now,before))}
            for label, value in [('Last month', before), ('Month to date', now)]]
    last = 'last month' in text
    selected = prior if last else current
    prefix = 'Last month' if last else 'Month to date'
    amounts = totals(selected)
    income, expense = amounts['INCOME'], amounts['EXPENSE']
    cats = categories(selected)
    if 'budget' in text:
        limits = budgets(uid, shift(first, -1) if last else first, selected)
        if not limits:
            return 'BUDGET', f'{prefix} • No category budgets set.'
        net = sum(b['limit'] - b['spent'] for b in limits)
        return 'BUDGET', f'{prefix} • {cash(abs(net))} ' + ('remaining' if net >= 0 else 'over budget') + ' across budgeted categories.'
    if not selected:
        return 'NO_DATA', f'{prefix} • No recorded transactions.'
    if any(k in text for k in ('highest', 'most', 'largest', 'biggest', 'top category')):
        if not cats:
            return 'CATEGORY', 'No recorded expenses for this period.'
        name, amount = cats.most_common(1)[0]
        share = f'{100*amount/income:.1f}% of income' if income else 'income unavailable'
        return 'CATEGORY', f'{prefix} • {name} leads at {cash(amount)} ({share}).'
    names = Category.query.filter_by(transaction_type='EXPENSE').all()
    name = next((c.name for c in names if any(re.search(r'\b'+re.escape(part)+r'\b', text)
                 for part in re.split(r'\s+(?:&|and)\s+|/', c.name.casefold()) if part)), None)
    if 'reduce' in text or 'cut' in text or 'what if' in text:
        rate = re.search(r'(?<![-.\d])(\d{1,3}(?:\.\d{1,2})?)\s*%', text)
        if not rate or Decimal(rate[1]) > 100 or not name:
            return 'SCENARIO', 'Specify an expense category and a percentage from 0 to 100.'
        delta = cats[name]*Decimal(rate[1])/100
        return 'SCENARIO', (f'Hypothetical • {prefix} • Reducing {name} by {rate[1]}% saves '
                            f'{cash(delta)}. Expenses would be {cash(expense-delta)}.')
    if name:
        return 'CATEGORY', f'{prefix} • {name} expenses: {cash(cats[name])}.'
    if 'sav' in text:
        return 'SAVINGS', f'{prefix} • Income less expenses: {cash(income-expense)}.'
    if any(k in text for k in ('income','earn','salary')):
        return 'INCOME', f'{prefix} • Income: {cash(income)}.'
    if any(k in text for k in ('spend','spent','expense','cost')):
        return 'TOTAL_EXPENSE', f'{prefix} • Expenses: {cash(expense)}.'
    return 'GENERAL_QUERY', 'Ask about expenses, savings, budgets, recurring charges or goals.'
