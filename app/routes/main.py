from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user

from app.models import Account, Transaction
from app.services.finance_service import get_financial_summary

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def landing():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return render_template('landing.html')


@main_bp.route('/about')
def about():
    return render_template('about.html', user=current_user)


@main_bp.route('/dashboard')
@login_required
def dashboard():
    summary = get_financial_summary(current_user.id)
    transactions = (
        Transaction.query
        .filter_by(user_id=current_user.id)
        .order_by(Transaction.date.desc())
        .limit(10)
        .all()
    )
    accounts = Account.query.filter_by(user_id=current_user.id).order_by(Account.name).all()

    return render_template(
        'dashboard.html',
        user=current_user,
        transactions=transactions,
        accounts=accounts,
        summary=summary,
    )


@main_bp.route('/profile')
@login_required
def profile():
    summary = get_financial_summary(current_user.id)
    account_count = Account.query.filter_by(user_id=current_user.id).count()
    tx_count = Transaction.query.filter_by(user_id=current_user.id).count()
    return render_template(
        'profile.html',
        user=current_user,
        summary=summary,
        account_count=account_count,
        tx_count=tx_count,
    )
