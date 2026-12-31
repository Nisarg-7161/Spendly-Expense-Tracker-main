import csv
import io
from flask import Blueprint, render_template, request, Response
from flask_login import login_required, current_user

from app.models import Transaction

reports_bp = Blueprint('reports', __name__)


def _filtered_transactions(user_id):
    tx_type = (request.args.get('type') or 'All').strip()
    category = (request.args.get('category') or 'All').strip()
    search = (request.args.get('q') or '').strip().lower()

    query = Transaction.query.filter_by(user_id=user_id)
    if tx_type in ('Income', 'Expense'):
        query = query.filter_by(type=tx_type)
    if category and category != 'All':
        query = query.filter_by(category=category)

    transactions = query.order_by(Transaction.date.desc()).all()
    if search:
        transactions = [
            t for t in transactions
            if search in (t.description or '').lower()
            or search in (t.category or '').lower()
            or search in (t.payment_mode or '').lower()
        ]
    return transactions, tx_type, category, search


@reports_bp.route('/reports')
@login_required
def index():
    transactions, tx_type, category, search = _filtered_transactions(current_user.id)
    all_categories = sorted({
        t.category for t in Transaction.query.filter_by(user_id=current_user.id).all()
    })

    total_income = sum(t.amount for t in transactions if t.type == 'Income')
    total_expense = sum(t.amount for t in transactions if t.type == 'Expense')

    return render_template(
        'reports.html',
        user=current_user,
        transactions=transactions,
        all_categories=all_categories,
        selected_type=tx_type,
        selected_category=category,
        search_query=search,
        total_income=round(total_income, 2),
        total_expense=round(total_expense, 2),
        total_balance=round(total_income - total_expense, 2),
    )


@reports_bp.route('/reports/export.csv')
@login_required
def export_csv():
    transactions, _, _, _ = _filtered_transactions(current_user.id)

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Date', 'Type', 'Category', 'Amount', 'Account / Mode', 'Description'])
    for t in transactions:
        writer.writerow([
            t.date.strftime('%Y-%m-%d %H:%M') if t.date else '',
            t.type,
            t.category,
            f'{t.amount:.2f}',
            t.payment_mode or '—',
            t.description or '',
        ])

    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=spendly_transactions.csv'},
    )
