# Retail Banking Web App

A secure, auditable retail banking application with double-entry ledger, role-based access control, and real-time account management.

## Features

### Core Banking
- **Account Management**: Savings and Checking/Current accounts
- **Transactions**: Deposits, withdrawals, transfers between accounts
- **Interest Accrual**: Daily calculation, monthly credit to accounts
- **Real-time Balances**: Instant balance updates after transactions

### Security & Audit
- **Double-Entry Ledger**: Every transaction creates balanced debit/credit entries
- **Tamper Detection**: SHA-256 hashing with chain integrity verification
- **Audit Trail**: Complete transaction history with timestamps
- **Role-Based Access**: Customer, Admin, Auditor roles
- **JWT Authentication**: Secure token-based authentication
- **Password Security**: Bcrypt hashing with salt

### Account Types
- **Savings Account**: 3.5% annual interest
- **Checking/Current Account**: 0.5% annual interest

## Tech Stack

- **Backend**: FastAPI (Python)
- **Frontend**: React 18
- **Database**: SQLite3 with SQLAlchemy 2.0.46
- **Authentication**: JWT + Bcrypt
- **API**: RESTful with OpenAPI documentation

## Quick Start

### Prerequisites
- Python 3.9+
- Node.js 16+
- pip and npm

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create `.env` file:
```bash
cp .env.example .env
```

5. Run the server:
```bash
python -m uvicorn app.main:app --reload
```

Backend runs on `http://localhost:8000`

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Create `.env` file:
```bash
cp .env.example .env
```

4. Start development server:
```bash
npm run dev
```

Frontend runs on `http://localhost:5173`

## API Documentation

Once backend is running, visit `http://localhost:8000/docs` for interactive API documentation.

### Key Endpoints

#### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login and get JWT token
- `GET /auth/me` - Get current user info

#### Accounts
- `POST /accounts/` - Create new account
- `GET /accounts/` - List user's accounts
- `GET /accounts/{account_id}` - Get account details
- `GET /accounts/{account_id}/balance` - Get current balance

#### Transactions
- `POST /transactions/{account_id}/deposit` - Deposit funds
- `POST /transactions/{account_id}/withdraw` - Withdraw funds
- `POST /transactions/{account_id}/transfer` - Transfer between accounts
- `GET /transactions/{account_id}/history` - Get transaction history
- `GET /transactions/{account_id}/ledger` - Get audit trail (ledger entries)

#### Admin
- `POST /admin/interest/process-monthly` - Process monthly interest
- `GET /admin/audit-logs` - View audit logs
- `GET /admin/users` - List all users
- `PATCH /admin/users/{user_id}/deactivate` - Deactivate user

## Database Schema

### Users
- id, email, full_name, hashed_password, role, is_active, created_at, updated_at

### Accounts
- id, account_number, account_type, owner_id, balance, interest_rate, last_interest_accrual, is_active, created_at, updated_at

### Transactions
- id, transaction_id, account_id, transaction_type, amount, status, description, related_account_id, created_at, completed_at

### Ledger Entries (Double-Entry)
- id, transaction_id, account_id, debit, credit, entry_hash, previous_hash, created_at

### Audit Logs
- id, user_id, action, resource_type, resource_id, old_value, new_value, ip_address, created_at

## Security Features

### Authentication
- JWT tokens with 30-minute expiration
- Bcrypt password hashing with salt
- Token validation on protected routes

### Data Integrity
- SHA-256 hashing for ledger entries
- Chain integrity verification (previous_hash)
- Tamper detection on all financial records

### Authorization
- Role-based access control (RBAC)
- Customer: Access own accounts only
- Admin: Full system access
- Auditor: Read-only audit logs

### Audit Trail
- All transactions logged with timestamps
- User actions tracked in audit_logs table
- Immutable ledger entries for compliance

## Interest Calculation

### Daily Accrual
```
Daily Interest = (Balance × Annual Rate) / 365 / 100
```

### Monthly Credit
- Accumulated daily interest credited to account
- Recorded as INTEREST transaction type
- Double-entry ledger entry created

## Testing

### Manual Testing
1. Register a new user
2. Create Savings and Checking accounts
3. Deposit funds
4. Perform transfers
5. View transaction history and audit trail
6. Check interest accrual

### API Testing
Use the Swagger UI at `http://localhost:8000/docs` to test all endpoints.

## Deployment

### Production Checklist
- [ ] Change SECRET_KEY in .env
- [ ] Set DEBUG=False
- [ ] Use PostgreSQL instead of SQLite
- [ ] Enable HTTPS
- [ ] Configure CORS for production domain
- [ ] Set up database backups
- [ ] Enable audit logging to external service
- [ ] Configure rate limiting
- [ ] Set up monitoring and alerts

## Future Enhancements

- Term deposits with fixed rates
- Loan products with amortization
- Bill payments and recurring transfers
- Mobile app (React Native)
- Advanced reporting and analytics
- Multi-currency support
- Two-factor authentication
- Biometric authentication
- Real-time notifications
- Blockchain audit trail

## License

MIT License - See LICENSE file for details

## Support

For issues or questions, please create an issue in the repository.
