from collections import Counter, defaultdict
from datetime import date, timedelta, timezone
from decimal import Decimal
from sqlalchemy.orm import joinedload
from models.transaction import Transaction
from models.budget import Budget
from services.financial_math import ZERO, change, shift, score, patterns, anomalies
from models.savings import Goal
from utils.date_utils import get_current_time


def period(mode, params, today):
    month = today.replace(day=1)
    if mode == 'week':
        return today - timedelta(days=today.weekday()), today
    if mode == 'last':
        return shift(month, -1), month - timedelta(days=1)
    if mode in ('month', 'three', 'six'):
        return shift(month, {'month': 0, 'three': -2, 'six': -5}[mode]), today
    if mode == 'custom':
        try:
            start, end = (date.fromisoformat(params.get(k)) for k in ('start', 'end'))
        except (TypeError, ValueError):
            raise ValueError('Select both dates.')
        if date(1900, 1, 1) <= start <= end <= today and (end-start).days <= 730:
            return start, end
    raise ValueError('Choose a past or current period up to two years.')


def records(uid, start, end):
    return Transaction.query.options(joinedload(Transaction.category)).filter(
        Transaction.user_id == uid, Transaction.transaction_date >= start,
        Transaction.transaction_date < end + timedelta(days=1)
    ).order_by(Transaction.transaction_date, Transaction.id).all()


def totals(rows):
    return {kind: sum((r.amount for r in rows if r.transaction_type == kind), ZERO)
            for kind in ('EXPENSE', 'INCOME')}


def categories(rows):
    result = Counter()
    for row in rows:
        if row.transaction_type == 'EXPENSE':
            result[row.category.name if row.category else 'Uncategorized'] += row.amount
    return result


def budgets(uid, month, rows):
    plans = Budget.query.filter_by(user_id=uid, month=month.month, year=month.year).all()
    spent = Counter()
    for row in rows:
        if row.transaction_type == 'EXPENSE':
            spent[row.category_id] += row.amount
    return [dict(name=b.category.name, limit=b.budget_amount, spent=spent[b.category_id],
                 ratio=spent[b.category_id] / b.budget_amount,
                 alert=spent[b.category_id]*100 >= b.budget_amount*Decimal(str(b.alert_threshold)))
            for b in plans if b.budget_amount > 0]


def health(uid):
    now = get_current_time()
    current = now.date().replace(day=1)
    months = defaultdict(list)
    for row in records(uid, shift(current, -8), now.date()):
        months[row.transaction_date.date().replace(day=1)].append(row)
    def local_day(stamp):
        return stamp.replace(tzinfo=timezone.utc).astimezone(now.tzinfo).date()

    funds = Goal.query.filter_by(user_id=uid, category='Emergency Fund').all()
    history = []
    for offset in range(-5, 1):
        month = shift(current, offset)
        end = min(shift(month, 1) - timedelta(days=1), now.date())
        rows = months[month]
        amounts = totals(rows)
        plans = budgets(uid, month, rows)
        prior = [totals(months[shift(month, -i)])['EXPENSE'] for i in (1, 2, 3)]
        eligible = [g for g in funds if g.start <= end and local_day(g.created_at) <= end
                    and (not g.archived_at or local_day(g.archived_at) > end)]
        target = sum((g.target for g in eligible), ZERO)
        saved = sum((c.amount for g in eligible for c in g.contributions
                     if local_day(c.created_at) <= end), ZERO)
        result = score(amounts['INCOME'], amounts['EXPENSE'], [p['ratio'] for p in plans],
                       prior, saved, target)
        history.append(dict(month=month.strftime('%b %Y'), score=result['score']))
    return dict(**result, updated=now.isoformat(), history=history,
                alerts=[p for p in plans if p['alert']])


def insights(uid, params):
    today = get_current_time().date()
    month = today.replace(day=1)
    start, end = period(params.get('period', 'month'), params, today)
    rows = records(uid, min(start - timedelta(days=180), shift(month, -5)), today)
    expenses = [r for r in rows if r.transaction_type == 'EXPENSE']
    selected = [r for r in expenses if start <= r.transaction_date.date() <= end]
    by_category, by_merchant = defaultdict(list), defaultdict(list)
    products, merchants, daily, weekly, weekdays, trend = [Counter() for _ in range(6)]
    selected_tags = set()
    for r in expenses:
        day = r.transaction_date.date()
        if day > end or day < start - timedelta(days=180):
            continue
        label = r.category.name if r.category else 'Uncategorized'
        merchant = (r.merchant_name or '').strip().casefold()
        by_category[label].append((day, r.amount))
        if merchant:
            by_merchant[merchant].append((day, r.amount))
        if day < start:
            continue
        if merchant:
            selected_tags.add(merchant)
            merchants[merchant] += 1
        for item in r.items:
            products[item.product_name] += item.quantity
        daily[day.isoformat()] += r.amount
        weekly[(day - timedelta(days=day.weekday())).isoformat()] += r.amount
        weekdays[day.strftime('%A')] += r.amount
    # Use six months of context even for a short selection.
    cursor = min(start.replace(day=1), shift(end.replace(day=1), -5))
    while cursor <= end:
        trend[cursor.strftime('%Y-%m')] = ZERO
        cursor = shift(cursor, 1)
    for r in expenses:
        key = r.transaction_date.strftime('%Y-%m')
        if key in trend and r.transaction_date.date() <= end:
            trend[key] += r.amount
    cats = categories(selected)
    current = categories([r for r in expenses if r.transaction_date.date() >= month])
    previous = categories([r for r in expenses if shift(month, -1) <= r.transaction_date.date() < month])
    a, b = sum(current.values(), ZERO), sum(previous.values(), ZERO)
    return dict(start=start.isoformat(), end=end.isoformat(), total=sum(cats.values(), ZERO),
                count=len(selected), categories=cats.most_common(), highest=next(iter(cats.most_common(1)), None),
                daily=sorted(daily.items()), weekly=sorted(weekly.items()), weekdays=weekdays.most_common(),
                products=products.most_common(10), merchants=merchants.most_common(10),
                trend=list(trend.items()), current=a, previous=b, change=change(a, b),
                recurring=[p for p in patterns(by_merchant) if p['name'] in selected_tags],
                anomalies=[p for p in anomalies(by_category) if p['date'] >= start])
