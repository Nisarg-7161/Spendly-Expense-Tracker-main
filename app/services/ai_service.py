"""
AI Analytics Service for Spendly
================================
1. Category breakdowns (Expense & Income)
2. Monthly Income vs Expense comparison
3. Linear Regression (numpy.polyfit) 7-day spending forecast
4. Z-Score Anomaly Detection (numpy)
"""

from collections import defaultdict
from datetime import datetime, timedelta, timezone

import numpy as np
from app.models import Transaction


def get_category_totals(user_id, tx_type='Expense'):
    """Return sorted dict {category: total} for the given transaction type."""
    rows = Transaction.query.filter_by(user_id=user_id, type=tx_type).all()
    totals = defaultdict(float)
    for row in rows:
        totals[row.category] += row.amount
    return {
        k: round(v, 2)
        for k, v in sorted(totals.items(), key=lambda item: item[1], reverse=True)
    }


def _get_daily_spending(user_id, days=60):
    """Aggregate daily expense totals over the last *days* days."""
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    expenses = (
        Transaction.query
        .filter(
            Transaction.user_id == user_id,
            Transaction.type == 'Expense',
            Transaction.date >= cutoff,
        )
        .order_by(Transaction.date)
        .all()
    )

    daily = defaultdict(float)
    for e in expenses:
        daily[e.date.strftime('%Y-%m-%d')] += e.amount

    if not daily:
        return [], []

    sorted_keys = sorted(daily.keys())
    start = datetime.strptime(sorted_keys[0], '%Y-%m-%d').date()
    end = datetime.now(timezone.utc).date()

    dates, amounts = [], []
    cur = start
    while cur <= end:
        key = cur.strftime('%Y-%m-%d')
        dates.append(key)
        amounts.append(round(daily.get(key, 0.0), 2))
        cur += timedelta(days=1)

    return dates, amounts


def get_monthly_comparison(user_id, months=6):
    """Return last *months* months of Income vs Expense totals."""
    rows = Transaction.query.filter_by(user_id=user_id).order_by(Transaction.date).all()
    monthly = defaultdict(lambda: {'Income': 0.0, 'Expense': 0.0})
    for r in rows:
        if r.date:
            key = r.date.strftime('%Y-%m')
            monthly[key][r.type] += r.amount

    sorted_months = sorted(monthly.keys())[-months:]
    labels = [datetime.strptime(m, '%Y-%m').strftime('%b %Y') for m in sorted_months]
    income = [round(monthly[m]['Income'], 2) for m in sorted_months]
    expense = [round(monthly[m]['Expense'], 2) for m in sorted_months]
    return {'labels': labels, 'income': income, 'expense': expense}


def get_spending_forecast(user_id, forecast_days=7):
    """Fit a linear regression model (numpy.polyfit) and return forecast JSON."""
    dates, amounts = _get_daily_spending(user_id, days=60)
    if len(amounts) < 3:
        return {
            'has_enough_data': False,
            'message': 'Add at least 3 days of expenses to unlock AI spending forecasts.',
            'labels': [],
            'actual': [],
            'trend': [],
        }

    x = np.arange(len(amounts), dtype=float)
    y = np.array(amounts, dtype=float)
    slope, intercept = np.polyfit(x, y, 1)

    total_len = len(amounts) + forecast_days
    fx = np.arange(total_len, dtype=float)
    fy = np.maximum(0.0, slope * fx + intercept)

    last_date = datetime.strptime(dates[-1], '%Y-%m-%d').date()
    future_dates = [
        (last_date + timedelta(days=i)).strftime('%Y-%m-%d')
        for i in range(1, forecast_days + 1)
    ]

    all_dates = dates + future_dates
    labels = [datetime.strptime(d, '%Y-%m-%d').strftime('%d %b') for d in all_dates]
    actual_series = amounts + [None] * forecast_days
    trend_series = [round(float(v), 2) for v in fy]

    next_week_est = round(float(sum(fy[-forecast_days:])), 2)
    avg_daily = round(float(np.mean(y)), 2)

    return {
        'has_enough_data': True,
        'labels': labels,
        'actual': actual_series,
        'trend': trend_series,
        'history_count': len(amounts),
        'slope': round(float(slope), 2),
        'direction': 'increasing' if slope > 0 else 'decreasing',
        'avg_daily': avg_daily,
        'next_week_est': next_week_est,
        'forecast_days': forecast_days,
    }


def detect_anomalies(user_id, threshold=2.0):
    """Detect unusual daily spending spikes using Z-score."""
    dates, amounts = _get_daily_spending(user_id, days=60)
    if len(amounts) < 5:
        return []

    data = np.array(amounts, dtype=float)
    mean = float(np.mean(data))
    std = float(np.std(data))
    if std == 0:
        return []

    anomalies = []
    for date_str, amt in zip(dates, amounts):
        z = (amt - mean) / std
        if z > threshold:
            anomalies.append({
                'date': datetime.strptime(date_str, '%Y-%m-%d').strftime('%d %b %Y'),
                'amount': round(amt, 2),
                'z_score': round(float(z), 2),
                'severity': 'High' if z > 3.0 else 'Medium',
            })

    return list(reversed(anomalies))


def get_analytics_payload(user_id):
    """Return full analytics payload for /charts and /api/analytics."""
    return {
        'expense_categories': get_category_totals(user_id, 'Expense'),
        'income_categories': get_category_totals(user_id, 'Income'),
        'monthly_comparison': get_monthly_comparison(user_id, months=6),
        'forecast': get_spending_forecast(user_id, forecast_days=7),
        'anomalies': detect_anomalies(user_id, threshold=2.0),
    }
