from datetime import datetime, timezone
from app import db
from app.models import Account, Transaction


def get_financial_summary(user_id):
    """Compute income, expense, net cashflow, savings rate, and account balances."""
    transactions = Transaction.query.filter_by(user_id=user_id).all()
    accounts = Account.query.filter_by(user_id=user_id).all()

    total_income = sum(t.amount for t in transactions if t.type == 'Income')
    total_expense = sum(t.amount for t in transactions if t.type == 'Expense')
    net_cashflow = total_income - total_expense
    total_account_balance = sum(a.balance for a in accounts)
    savings_rate = ((net_cashflow / total_income) * 100) if total_income > 0 else 0.0

    return {
        'total_income': round(total_income, 2),
        'total_expense': round(total_expense, 2),
        'net_cashflow': round(net_cashflow, 2),
        'total_account_balance': round(total_account_balance, 2),
        'savings_rate': round(max(savings_rate, 0.0), 1),
    }


def create_transaction(user_id, amount, category, tx_type, account_id=None,
                       description='', payment_mode='', date=None):
    """Create a transaction and atomically update the linked account balance."""
    if tx_type not in ('Income', 'Expense'):
        raise ValueError('Transaction type must be Income or Expense.')
    if amount <= 0:
        raise ValueError('Amount must be greater than 0.')
    if not category:
        raise ValueError('Category is required.')

    account = None
    if account_id:
        account = Account.query.filter_by(id=account_id, user_id=user_id).first()
        if not account:
            raise ValueError('Selected account not found.')
        if tx_type == 'Income':
            account.balance = round(account.balance + amount, 2)
        else:
            account.balance = round(account.balance - amount, 2)
        payment_mode = f"{account.name} ({account.type})"

    tx = Transaction(
        amount=round(amount, 2),
        category=category.strip(),
        type=tx_type,
        description=(description or '').strip(),
        payment_mode=(payment_mode or 'Cash').strip(),
        date=date or datetime.now(timezone.utc),
        user_id=user_id,
        account_id=account.id if account else None,
    )
    db.session.add(tx)
    db.session.commit()
    return tx


def delete_transaction(user_id, transaction_id):
    """Delete a transaction and reverse its effect on the linked account balance."""
    tx = Transaction.query.filter_by(id=transaction_id, user_id=user_id).first()
    if not tx:
        return False

    if tx.account_id:
        account = Account.query.filter_by(id=tx.account_id, user_id=user_id).first()
        if account:
            if tx.type == 'Income':
                account.balance = round(account.balance - tx.amount, 2)
            else:
                account.balance = round(account.balance + tx.amount, 2)

    db.session.delete(tx)
    db.session.commit()
    return True
