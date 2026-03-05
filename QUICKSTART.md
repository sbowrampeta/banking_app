# Quick Start Guide

## Servers Running ✅

Both the backend and frontend servers are now running:

### Backend (FastAPI)
- **URL**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Status**: Running on Uvicorn with auto-reload enabled

### Frontend (React)
- **URL**: http://localhost:5173
- **Status**: Running on Vite dev server

## Access the Application

1. **Open the app**: Visit http://localhost:5173 in your browser
2. **Create an account**: Click "Register here" and fill in your details
3. **Login**: Use your credentials to log in
4. **Create accounts**: Create Savings and Checking accounts
5. **Make transactions**: Deposit, withdraw, and transfer funds
6. **View audit trail**: Check the ledger entries with tamper-detection hashes

## API Documentation

Visit http://localhost:8000/docs to explore all API endpoints with interactive testing.

### Key Endpoints

**Authentication**
- `POST /auth/register` - Create new account
- `POST /auth/login` - Login and get JWT token
- `GET /auth/me` - Get current user

**Accounts**
- `POST /accounts/` - Create new account
- `GET /accounts/` - List your accounts
- `GET /accounts/{id}` - Get account details
- `GET /accounts/{id}/balance` - Get balance

**Transactions**
- `POST /transactions/{id}/deposit` - Deposit funds
- `POST /transactions/{id}/withdraw` - Withdraw funds
- `POST /transactions/{id}/transfer` - Transfer between accounts
- `GET /transactions/{id}/history` - Transaction history
- `GET /transactions/{id}/ledger` - Audit trail (ledger entries)

**Admin**
- `POST /admin/interest/process-monthly` - Process monthly interest
- `GET /admin/audit-logs` - View audit logs
- `GET /admin/users` - List all users

## Test Credentials

You can create test accounts through the registration page.

## Database

The SQLite database is automatically created at `backend/banking.db` on first run.

## Features to Try

1. **Double-Entry Ledger**: Every transaction creates balanced debit/credit entries
2. **Tamper Detection**: Ledger entries have SHA-256 hashes for integrity verification
3. **Interest Accrual**: Daily calculation, monthly credit (3.5% for savings, 0.5% for checking)
4. **Real-time Balances**: Instant updates after transactions
5. **Audit Trail**: Complete transaction history with timestamps
6. **Role-Based Access**: Customer, Admin, Auditor roles

## Troubleshooting

### Backend won't start
- Check if port 8000 is available
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check for Python version compatibility (3.9+)

### Frontend won't start
- Check if port 5173 is available
- Ensure Node.js is installed (16+)
- Run `npm install` if dependencies are missing

### API connection issues
- Ensure backend is running on http://localhost:8000
- Check CORS configuration in `backend/app/main.py`
- Verify frontend `.env` has correct API URL

## Next Steps

- Review the architecture in `ARCHITECTURE.md`
- Check security features in `SECURITY.md`
- Explore the codebase structure in `project_structure.md`
- Read the full documentation in `README.md`

## Stopping the Servers

To stop the servers:
- Backend: Press Ctrl+C in the backend terminal
- Frontend: Press Ctrl+C in the frontend terminal

Enjoy your retail banking application! 🏦
