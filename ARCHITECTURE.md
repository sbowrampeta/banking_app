# Architecture Documentation

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     React Frontend                          │
│              (Dashboard, Accounts, Transactions)            │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP/REST
                         │
┌────────────────────────▼────────────────────────────────────┐
│                    FastAPI Backend                          │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Routes (Auth, Accounts, Transactions, Admin)        │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Services (Business Logic)                           │  │
│  │ - AuthService, AccountService                       │  │
│  │ - TransactionService, InterestService               │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Security (JWT, Bcrypt, Encryption)                 │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │ SQLAlchemy ORM
                         │
┌────────────────────────▼────────────────────────────────────┐
│                   SQLite Database                           │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Users, Accounts, Transactions                       │  │
│  │ LedgerEntries (Double-Entry), AuditLogs             │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## Backend Architecture

### Layered Design

#### 1. Routes Layer (`app/routes/`)
- HTTP endpoint definitions
- Request/response validation
- Route-level authorization

#### 2. Services Layer (`app/services/`)
- Business logic implementation
- Transaction processing
- Interest calculations
- Account management

#### 3. Models Layer (`app/models/`)
- SQLAlchemy ORM models
- Database schema definition
- Relationships between entities

#### 4. Security Layer (`app/security/`)
- JWT token generation/validation
- Password hashing (bcrypt)
- Encryption utilities
- Tamper detection

#### 5. Database Layer (`app/database.py`)
- SQLAlchemy engine configuration
- Session management
- Connection pooling

## Data Flow

### Deposit Transaction Flow

```
1. User submits deposit request
   ↓
2. Route handler validates input
   ↓
3. Service layer processes deposit:
   - Create Transaction record
   - Create LedgerEntry (credit)
   - Update Account balance
   - Commit to database
   ↓
4. Response returned to frontend
   ↓
5. Frontend updates UI with new balance
```

### Double-Entry Ledger

Every transaction creates balanced entries:

```
Deposit $100:
  LedgerEntry 1: Account A, Debit=0, Credit=100
  
Withdrawal $50:
  LedgerEntry 1: Account A, Debit=50, Credit=0
  
Transfer $75 (A→B):
  LedgerEntry 1: Account A, Debit=75, Credit=0
  LedgerEntry 2: Account B, Debit=0, Credit=75
```

### Tamper Detection

Each ledger entry includes:
- `entry_hash`: SHA-256 of (debit, credit, account_id, previous_hash)
- `previous_hash`: Hash of previous entry (chain integrity)

Verification:
```python
calculated_hash = hash_entry(debit, credit, account_id, previous_hash)
is_valid = calculated_hash == stored_entry_hash
```

## Frontend Architecture

### Component Structure

```
App
├── LoginPage
├── RegisterPage
├── DashboardPage
│   └── Account Cards
└── AccountPage
    ├── Overview Tab
    ├── Transactions Tab
    └── Ledger Tab
```

### State Management

- Local component state with `useState`
- API calls via axios service layer
- Token stored in localStorage
- User info cached in localStorage

### API Service Layer

Centralized API calls with:
- Automatic token injection
- Error handling
- Request/response interceptors
- Logout on 401 errors

## Security Architecture

### Authentication Flow

```
1. User registers/logs in
   ↓
2. Backend validates credentials
   ↓
3. JWT token generated (30-min expiration)
   ↓
4. Token stored in localStorage
   ↓
5. Token included in Authorization header
   ↓
6. Backend validates token on each request
```

### Authorization Flow

```
1. Request arrives at route
   ↓
2. get_current_user dependency extracts token
   ↓
3. Token validated and user loaded
   ↓
4. require_role dependency checks user role
   ↓
5. Route handler executes if authorized
```

### Password Security

- Bcrypt hashing with automatic salt
- Passwords never stored in plain text
- Verification on login

## Database Design

### Normalization

- 3NF design to prevent data anomalies
- Foreign keys for referential integrity
- Indexes on frequently queried columns

### Key Relationships

```
User (1) ──→ (Many) Account
User (1) ──→ (Many) AuditLog
Account (1) ──→ (Many) Transaction
Account (1) ──→ (Many) LedgerEntry
Transaction (1) ──→ (Many) LedgerEntry
```

### Audit Trail

All changes tracked:
- User actions in AuditLog
- Transaction history in Transaction
- Ledger entries in LedgerEntry
- Timestamps on all records

## Interest Calculation

### Daily Accrual Process

```
For each account:
  days_since_accrual = today - last_accrual_date
  for each day:
    daily_interest = balance × (annual_rate / 365 / 100)
    total_interest += daily_interest
  update last_accrual_date = today
```

### Monthly Credit Process

```
1. Calculate accumulated interest
2. Create INTEREST transaction
3. Create LedgerEntry (credit)
4. Update account balance
5. Record in audit log
```

## Error Handling

### Backend

- HTTPException for API errors
- Proper HTTP status codes
- Detailed error messages
- Validation errors from Pydantic

### Frontend

- Try-catch blocks around API calls
- User-friendly error messages
- Automatic logout on 401
- Form validation before submission

## Performance Considerations

### Database
- Indexes on foreign keys
- Indexes on frequently filtered columns
- Connection pooling
- Query optimization

### API
- Pagination for large result sets
- Caching of user data
- Efficient ORM queries

### Frontend
- Component memoization
- Lazy loading of routes
- Efficient state updates

## Scalability Path

### Current (MVP)
- SQLite for simplicity
- Single backend instance
- No caching layer

### Phase 2
- PostgreSQL for concurrency
- Redis for caching
- Load balancer

### Phase 3
- Microservices architecture
- Message queue for async processing
- Distributed ledger for audit trail
- Kubernetes deployment

## Compliance & Audit

### Regulatory Requirements
- PCI DSS: Secure payment handling
- SOX: Financial audit trails
- GDPR: Data privacy and retention

### Audit Features
- Immutable ledger entries
- Complete transaction history
- User action tracking
- Tamper detection
- Compliance reports

## Testing Strategy

### Unit Tests
- Service layer logic
- Utility functions
- Encryption/hashing

### Integration Tests
- API endpoints
- Database operations
- Transaction flows

### E2E Tests
- User registration
- Account creation
- Transaction processing
- Interest accrual

## Deployment Architecture

### Development
- Local SQLite database
- Hot reload enabled
- Debug mode on

### Production
- PostgreSQL database
- HTTPS only
- Rate limiting
- Monitoring and logging
- Automated backups
- Disaster recovery plan
