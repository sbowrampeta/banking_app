# Retail Banking Web App - Project Structure

## Directory Layout
```
retail-banking/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── account.py
│   │   │   └── transaction.py
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── account.py
│   │   │   └── transaction.py
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py
│   │   │   ├── accounts.py
│   │   │   ├── transactions.py
│   │   │   └── admin.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── auth_service.py
│   │   │   ├── account_service.py
│   │   │   ├── transaction_service.py
│   │   │   └── interest_service.py
│   │   ├── security/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py
│   │   │   └── encryption.py
│   │   └── utils/
│   │       ├── __init__.py
│   │       └── audit.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── App.jsx
│   │   └── index.css
│   ├── package.json
│   └── .env.example
└── README.md
```

## Key Features
- Double-entry ledger system
- Role-based access control (Customer, Admin, Auditor)
- Interest accrual (daily calculation, monthly credit)
- Tamper-evident audit trail
- Secure authentication (JWT + bcrypt)
- Account types: Savings, Checking/Current
