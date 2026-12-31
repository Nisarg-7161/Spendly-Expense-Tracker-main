# Spendly — AI-Powered Expense Management System

Spendly is a clean, modular Flask personal finance application featuring a **Warm Alabaster & Deep Emerald** interface, real-time account balance synchronization, interactive Chart.js analytics, and NumPy-powered spending forecasts & anomaly detection.

## Features
- **Authentication:** Secure signup, login, and session management via Flask-Login & Werkzeug password hashing.
- **Synced Accounts:** Manage Bank, UPI, Cash, Card, and Savings accounts with automatic balance updates on every transaction.
- **Dashboard & Reports:** Real-time KPIs (Account Balance, Income, Expense, Savings Rate), transaction filtering, and CSV export.
- **AI Analytics:** Interactive Chart.js visualizations backed by NumPy **Linear Regression** (7-day spending forecast) and **Z-Score Anomaly Detection**.

## Project Structure
```
├── app/
│   ├── __init__.py          # App factory & extensions
│   ├── config.py            # Environment-driven configuration
│   ├── models.py            # User, Account, Transaction SQLAlchemy models
│   ├── routes/              # Modular Flask blueprints
│   ├── services/            # Finance sync & NumPy AI analytics
│   ├── static/              # Warm Alabaster & Emerald CSS + JS
│   └── templates/           # Unified Jinja2 templates
├── run.py                   # Application entry point
├── seed_data.py             # Fresh database seeder
├── requirements.txt
└── .env.example
```

## Quick Start
```bash
python -m venv venv
# Windows: venv\Scripts\activate
pip install -r requirements.txt
python seed_data.py
python run.py
```
Open `http://127.0.0.1:5000` (Demo login: `test@test.com` / `password`).
