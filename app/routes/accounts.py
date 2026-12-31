from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify
from flask_login import login_required, current_user

from app import db
from app.models import Account

accounts_bp = Blueprint('accounts', __name__)


@accounts_bp.route('/accounts', methods=['GET', 'POST'])
@login_required
def index():
    if request.method == 'POST':
        name = (request.form.get('name') or '').strip()
        number = (request.form.get('number') or '').strip() or '—'
        acc_type = (request.form.get('type') or '').strip() or 'General'
        balance_raw = request.form.get('balance')

        if not name or balance_raw is None or balance_raw == '':
            flash('Please fill in account name and balance.', category='error')
        else:
            try:
                balance = float(balance_raw)
                acc = Account(
                    name=name,
                    number=number,
                    type=acc_type,
                    balance=round(balance, 2),
                    user_id=current_user.id,
                )
                db.session.add(acc)
                db.session.commit()
                flash(f'Account "{name}" added!', category='success')
                return redirect(url_for('accounts.index'))
            except ValueError:
                flash('Balance must be a valid number.', category='error')
            except Exception as exc:
                db.session.rollback()
                flash(f'Could not add account: {exc}', category='error')

    user_accounts = Account.query.filter_by(user_id=current_user.id).order_by(Account.created_at.desc()).all()
    total_balance = round(sum(a.balance for a in user_accounts), 2)
    return render_template(
        'accounts.html',
        user=current_user,
        accounts=user_accounts,
        total_balance=total_balance,
    )


@accounts_bp.route('/accounts/update/<int:account_id>', methods=['POST'])
@login_required
def update(account_id):
    account = Account.query.filter_by(id=account_id, user_id=current_user.id).first()
    if not account:
        flash('Account not found.', category='error')
        return redirect(url_for('accounts.index'))

    name = (request.form.get('name') or '').strip()
    number = (request.form.get('number') or '').strip() or '—'
    acc_type = (request.form.get('type') or '').strip() or 'General'
    balance_raw = request.form.get('balance')

    if not name or balance_raw is None or balance_raw == '':
        flash('Please fill in account name and balance.', category='error')
        return redirect(url_for('accounts.index'))

    try:
        account.name = name
        account.number = number
        account.type = acc_type
        account.balance = round(float(balance_raw), 2)
        db.session.commit()
        flash(f'Account "{name}" updated.', category='success')
    except ValueError:
        flash('Balance must be a valid number.', category='error')
    except Exception as exc:
        db.session.rollback()
        flash(f'Error updating account: {exc}', category='error')

    return redirect(url_for('accounts.index'))


@accounts_bp.route('/accounts/delete/<int:account_id>', methods=['POST'])
@login_required
def delete(account_id):
    account = Account.query.filter_by(id=account_id, user_id=current_user.id).first()
    if not account:
        flash('Account not found.', category='error')
        return redirect(url_for('accounts.index'))

    try:
        db.session.delete(account)
        db.session.commit()
        flash('Account deleted.', category='success')
    except Exception as exc:
        db.session.rollback()
        flash(f'Error deleting account: {exc}', category='error')

    return redirect(url_for('accounts.index'))


@accounts_bp.route('/api/accounts', methods=['GET'])
@login_required
def api_list():
    user_accounts = Account.query.filter_by(user_id=current_user.id).order_by(Account.name).all()
    return jsonify([
        {
            'id': a.id,
            'name': a.name,
            'type': a.type,
            'balance': round(a.balance, 2),
        }
        for a in user_accounts
    ])
