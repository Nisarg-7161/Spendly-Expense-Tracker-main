from datetime import datetime, timezone
from flask_login import UserMixin
from app import db


def _utcnow():
    return datetime.now(timezone.utc)


class User(db.Model, UserMixin):
    """Registered application user."""
    __tablename__ = 'user'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password = db.Column(db.String(256), nullable=False)
    first_name = db.Column(db.String(150), nullable=False)
    gender = db.Column(db.String(20), nullable=False, default='Other')
    number = db.Column(db.String(20), nullable=False, default='')
    created_at = db.Column(db.DateTime(timezone=True), default=_utcnow)

    accounts = db.relationship(
        'Account', back_populates='user', cascade='all, delete-orphan', lazy=True
    )
    transactions = db.relationship(
        'Transaction', back_populates='user', cascade='all, delete-orphan', lazy=True
    )

    @property
    def initials(self):
        parts = (self.first_name or 'U').strip().split()
        if len(parts) >= 2:
            return (parts[0][0] + parts[1][0]).upper()
        return (parts[0][:2]).upper() if parts[0] else 'U'


class Account(db.Model):
    """User financial account (Bank, Cash, UPI, Card, Savings)."""
    __tablename__ = 'account'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    number = db.Column(db.String(100), nullable=False, default='—')
    type = db.Column(db.String(50), nullable=False, default='General')
    balance = db.Column(db.Float, nullable=False, default=0.0)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    created_at = db.Column(db.DateTime(timezone=True), default=_utcnow)

    user = db.relationship('User', back_populates='accounts')
    transactions = db.relationship(
        'Transaction', back_populates='account', lazy=True
    )


class Transaction(db.Model):
    """Income or Expense transaction optionally linked to an Account."""
    __tablename__ = 'transaction'

    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(20), nullable=False)  # 'Income' or 'Expense'
    description = db.Column(db.String(500), default='')
    payment_mode = db.Column(db.String(100), default='')
    date = db.Column(db.DateTime(timezone=True), default=_utcnow, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    account_id = db.Column(db.Integer, db.ForeignKey('account.id', ondelete='SET NULL'), nullable=True)

    user = db.relationship('User', back_populates='transactions')
    account = db.relationship('Account', back_populates='transactions')
