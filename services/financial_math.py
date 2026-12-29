"""Shared financial calculations. Amounts stay Decimal until JSON serialization."""
from calendar import monthrange
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from statistics import median

D = Decimal
ZERO = D(0)


def rounded(value):
    return D(value).quantize(D('0.01'), rounding=ROUND_HALF_UP)


def shift(day, months):
    year, month = divmod(day.year * 12 + day.month - 1 + months, 12)
    return date(year, month + 1, min(day.day, monthrange(year, month + 1)[1]))


def change(current, previous):
    return rounded((current - previous) * 100 / previous) if previous else None


def factor(value, weight):
    return rounded(min(D(1), max(ZERO, value)) * weight)


def score(income, expenses, budget_ratios, prior_months, emergency, target):
    missing = []
    if income <= 0:
        missing.append('positive monthly income')
    if not budget_ratios:
        missing.append('a monthly budget')
    if len(prior_months) < 3 or min(prior_months) <= 0:
        missing.append('expenses in each of the previous three months')
    if target <= 0:
        missing.append('an emergency fund goal')
    if missing:
        return {'score': None, 'missing': missing}
    mean = sum(prior_months) / D(3)
    deviation = sum(abs(x - mean) for x in prior_months) / (3 * mean)
    values = [
        ('Savings', factor((income - expenses) / (income * D('.20')), 30), 30,
         'Aim to retain 20% of monthly income.'),
        ('Budget', factor(2 - max(budget_ratios), 30), 30,
         'Bring your most overdrawn budget back within its limit.'),
        ('Consistency', factor(1 - deviation, 20), 20,
         'Review large changes across the last three complete months.'),
        ('Emergency fund', factor(emergency / target, 20), 20,
         'Set aside part of your next surplus for emergencies.'),
    ]
    total = int(sum(row[1] for row in values).quantize(D(1), rounding=ROUND_HALF_UP))
    return {
        'score': total,
        'rating': ('Excellent' if total >= 80 else 'Good' if total >= 60
                   else 'Needs Improvement' if total >= 40 else 'Poor'),
        'factors': [dict(name=name, points=points, maximum=weight)
                    for name, points, weight, _ in values],
        'suggestions': [tip for _, points, weight, tip in values if points < weight],
    }


def patterns(groups):
    results = []
    for name, rows in groups.items():
        days = sorted(set(day for day, _ in rows))
        if len(days) < 3:
            continue
        gaps = [(b - a).days for a, b in zip(days, days[1:])]
        cadence = next((label for label, low, high in
                        [('weekly', 6, 8), ('monthly', 26, 33)]
                        if all(low <= gap <= high for gap in gaps[-3:])), None)
        if cadence:
            amounts = [amount for _, amount in rows[-4:]]
            typical = median(amounts)
            stable = all(abs(x - typical) <= typical / 10 for x in amounts)
            results.append(dict(name=name, cadence=cadence, amount=rounded(typical),
                                subscription=stable, evidence=rows[-4:]))
    return results


def anomalies(groups):
    results = []
    for category, rows in groups.items():
        prior = []
        for day, amount in rows:
            if len(prior) >= 5:
                baseline = median(prior)
                mad = median([abs(x - baseline) for x in prior])
                if amount > max(2 * baseline, baseline + 3 * mad):
                    results.append(dict(category=category, date=day, amount=amount,
                                        baseline=rounded(baseline), count=len(prior)))
            prior.append(amount)
    return results
