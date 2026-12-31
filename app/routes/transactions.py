from flask import Blueprint, request, jsonify, flash
from flask_login import login_required, current_user

from app.services.finance_service import create_transaction, delete_transaction

transactions_bp = Blueprint('transactions', __name__)


@transactions_bp.route('/add-expense', methods=['POST'])
@login_required
def add():
    try:
        amount_raw = request.form.get('amount')
        category = (request.form.get('category') or '').strip()
        tx_type = (request.form.get('type') or '').strip()
        account_id_raw = request.form.get('accountId') or request.form.get('paymentMode')
        description = (request.form.get('description') or '').strip()

        if not amount_raw or not category or category == 'Select category' or not tx_type:
            return jsonify({'success': False, 'message': 'Please fill in all required fields.'}), 400

        try:
            amount = float(amount_raw)
        except ValueError:
            return jsonify({'success': False, 'message': 'Invalid amount.'}), 400

        account_id = None
        if account_id_raw and str(account_id_raw).isdigit():
            account_id = int(account_id_raw)

        tx = create_transaction(
            user_id=current_user.id,
            amount=amount,
            category=category,
            tx_type=tx_type,
            account_id=account_id,
            description=description,
        )
        flash(f'{tx_type} of ₹{tx.amount:,.2f} added!', category='success')
        return jsonify({'success': True, 'id': tx.id})

    except ValueError as exc:
        return jsonify({'success': False, 'message': str(exc)}), 400
    except Exception as exc:
        return jsonify({'success': False, 'message': f'Server error: {exc}'}), 500


@transactions_bp.route('/delete-expense/<int:expense_id>', methods=['POST'])
@login_required
def delete(expense_id):
    deleted = delete_transaction(current_user.id, expense_id)
    if deleted:
        flash('Transaction deleted and account balance updated.', category='success')
        return jsonify({'success': True})
    return jsonify({'success': False, 'message': 'Transaction not found.'}), 404
