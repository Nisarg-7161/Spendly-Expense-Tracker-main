"""Fresh database seeder for Spendly."""
import random
from datetime import datetime, timedelta, timezone
from werkzeug.security import generate_password_hash

from app import create_app, db
from app.models import User, Account, Transaction
from app.services.finance_service import create_transaction

app = create_app()


def seed():
    with app.app_context():
        db.drop_all()
        db.create_all()

        user = User(
            email='test@test.com',
            first_name='Demo User',
            password=generate_password_hash('password'),
            gender='Male',
            number='9876543210',
        )
        db.session.add(user)
        db.session.commit()

        hdfc = Account(name='HDFC Savings', number='****4821', type='Bank', balance=50000.0, user_id=user.id)
        upi = Account(name='GPay UPI', number='demo@okaxis', type='UPI', balance=8500.0, user_id=user.id)
        cash = Account(name='Cash Wallet', number='Pocket', type='Cash', balance=3500.0, user_id=user.id)
        db.session.add_all([hdfc, upi, cash])
        db.session.commit()

        accounts = [hdfc, upi, cash]
        now = datetime.now(timezone.utc)

        # Seed monthly salaries
        for m in (45, 15):
            create_transaction(
                user_id=user.id,
                amount=45000.0,
                category='Salary',
                tx_type='Income',
                account_id=hdfc.id,
                description='Monthly Salary Credit',
                date=now - timedelta(days=m),
            )

        # Seed 60 days of expenses + 1 anomaly
        categories = ['Food', 'Transportation', 'Utilities', 'Entertainment', 'Shopping', 'Bills']
        for i in range(60):
            tx_date = now - timedelta(days=(60 - i))
            amount = round(random.uniform(120, 480) + (i * 4.5), 2)
            cat = random.choice(categories)
            desc = f'{cat} expense'

            if i == 52:
                amount = 6500.0
                cat = 'Shopping'
                desc = 'Electronics purchase (AI Anomaly)'

            acc = random.choice(accounts)
            create_transaction(
                user_id=user.id,
                amount=amount,
                category=cat,
                tx_type='Expense',
                account_id=acc.id,
                description=desc,
                date=tx_date,
            )

        print("Fresh database seeded successfully!")
        print("Login -> Email: test@test.com | Password: password")


if __name__ == '__main__':
    seed()
