# Security Documentation

## Overview

This document outlines the security measures implemented in the retail banking application to protect customer data, prevent fraud, and ensure regulatory compliance.

## Authentication & Authorization

### JWT (JSON Web Tokens)

**Implementation:**
- Tokens generated on successful login
- 30-minute expiration time
- HS256 algorithm with secret key
- Token stored in localStorage (frontend)

**Security:**
- Tokens validated on every protected request
- Expired tokens trigger re-authentication
- Invalid tokens rejected with 401 Unauthorized

```python
# Token generation
token = create_access_token(data={"sub": user.id, "email": user.email})

# Token validation
payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
```

### Password Security

**Bcrypt Hashing:**
- Automatic salt generation
- Configurable work factor (default: 12)
- Resistant to rainbow table attacks
- Resistant to GPU/ASIC attacks

```python
# Password hashing
hashed = pwd_context.hash(password)

# Password verification
is_valid = pwd_context.verify(plain_password, hashed_password)
```

### Role-Based Access Control (RBAC)

**Roles:**
- `CUSTOMER`: Access own accounts only
- `ADMIN`: Full system access
- `AUDITOR`: Read-only audit logs

**Implementation:**
```python
@router.post("/admin/interest/process-monthly")
async def process_monthly_interest(
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    # Only admins can execute
```

## Data Protection

### Encryption

**Ledger Entry Hashing:**
- SHA-256 hashing for tamper detection
- Chain integrity verification
- Immutable audit trail

```python
entry_hash = hash_entry(debit, credit, account_id, previous_hash)
```

**Hash Verification:**
```python
calculated_hash = hash_entry(debit, credit, account_id, previous_hash)
is_valid = calculated_hash == stored_entry_hash
```

### Double-Entry Ledger

**Principle:**
- Every transaction creates balanced debit/credit entries
- Prevents unauthorized balance modifications
- Enables transaction reconciliation

**Example:**
```
Transfer $100 from Account A to Account B:
  LedgerEntry 1: Account A, Debit=100, Credit=0
  LedgerEntry 2: Account B, Debit=0, Credit=100
  Total Debits = Total Credits = $100
```

### Database Security

**SQLite Considerations:**
- File-based database (use PostgreSQL in production)
- No built-in encryption (use encrypted filesystem)
- Limited concurrent access (use PostgreSQL in production)

**Production Recommendations:**
- Use PostgreSQL with SSL connections
- Enable row-level security (RLS)
- Encrypt sensitive columns
- Regular backups with encryption

## API Security

### CORS (Cross-Origin Resource Sharing)

**Configuration:**
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Production:**
- Restrict to specific domains
- Disable credentials if not needed
- Limit allowed methods

### Input Validation

**Pydantic Schemas:**
- Type validation
- Range validation
- Format validation
- Required field validation

```python
class DepositRequest(BaseModel):
    amount: float  # Must be float
    description: Optional[str] = None
```

### Rate Limiting

**Recommended Implementation:**
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/auth/login")
@limiter.limit("5/minute")
def login(request: Request, ...):
    pass
```

## Transaction Security

### Transaction Atomicity

**Database Transactions:**
- All-or-nothing execution
- Rollback on error
- Prevents partial updates

```python
try:
    # Create transaction
    # Create ledger entries
    # Update balances
    db.commit()
except Exception:
    db.rollback()
    raise
```

### Concurrency Control

**Optimistic Locking:**
- Version field on accounts
- Detect concurrent modifications
- Prevent lost updates

**Pessimistic Locking:**
- Row-level locks during transaction
- Prevents race conditions
- Use in high-concurrency scenarios

### Amount Validation

```python
if amount <= 0:
    raise HTTPException(detail="Amount must be positive")

if account.balance < amount:
    raise HTTPException(detail="Insufficient funds")
```

## Audit & Compliance

### Audit Logging

**Tracked Actions:**
- User registration/login
- Account creation
- Transactions (deposit, withdrawal, transfer)
- Interest accrual
- Admin actions
- Failed authentication attempts

**Audit Log Fields:**
- user_id: Who performed the action
- action: What action was performed
- resource_type: What was affected
- resource_id: Which resource
- old_value: Previous state
- new_value: New state
- ip_address: Source IP
- created_at: Timestamp

### Immutable Ledger

**Properties:**
- Entries never deleted
- Entries never modified
- Hash chain prevents tampering
- Complete transaction history

### Compliance Features

**PCI DSS:**
- No credit card storage
- Secure password handling
- Access control
- Audit trails

**SOX:**
- Financial audit trails
- Change tracking
- User accountability
- Data integrity

**GDPR:**
- Data minimization
- User consent
- Right to deletion (with audit trail preservation)
- Data breach notification

## Threat Mitigation

### SQL Injection

**Prevention:**
- SQLAlchemy ORM (parameterized queries)
- No string concatenation in queries
- Input validation

```python
# Safe (ORM)
user = db.query(User).filter(User.email == email).first()

# Unsafe (never do this)
query = f"SELECT * FROM users WHERE email = '{email}'"
```

### Cross-Site Scripting (XSS)

**Prevention:**
- React auto-escapes content
- No innerHTML usage
- Content Security Policy headers

### Cross-Site Request Forgery (CSRF)

**Prevention:**
- SameSite cookie attribute
- CSRF tokens (if using cookies)
- Origin validation

### Brute Force Attacks

**Prevention:**
- Rate limiting on login endpoint
- Account lockout after failed attempts
- Exponential backoff

### Man-in-the-Middle (MITM)

**Prevention:**
- HTTPS only (production)
- HSTS headers
- Certificate pinning (mobile apps)

## Secrets Management

### Environment Variables

**Sensitive Data:**
- SECRET_KEY: JWT signing key
- DATABASE_URL: Database connection string
- API_KEYS: Third-party service keys

**Storage:**
- `.env` file (development only)
- Environment variables (production)
- Secrets manager (AWS Secrets Manager, HashiCorp Vault)

**Never:**
- Commit secrets to version control
- Log sensitive data
- Expose in error messages

## Monitoring & Alerting

### Security Monitoring

**Events to Monitor:**
- Failed login attempts
- Unauthorized access attempts
- Large transactions
- Unusual account activity
- Admin actions
- System errors

### Logging

**Log Levels:**
- ERROR: Security incidents
- WARNING: Suspicious activity
- INFO: Normal operations
- DEBUG: Development only

**Log Storage:**
- Centralized logging (ELK, Splunk)
- Encrypted storage
- Retention policy
- Tamper-proof

## Incident Response

### Security Incident Procedure

1. **Detection**: Monitor alerts and logs
2. **Containment**: Isolate affected systems
3. **Investigation**: Analyze logs and audit trail
4. **Remediation**: Fix vulnerabilities
5. **Recovery**: Restore normal operations
6. **Post-Incident**: Review and improve

### Data Breach Response

1. Notify affected users
2. Notify regulatory authorities
3. Preserve evidence
4. Conduct forensic analysis
5. Implement corrective measures
6. Document lessons learned

## Security Checklist

### Development
- [ ] Use strong SECRET_KEY
- [ ] Enable HTTPS in development
- [ ] Validate all inputs
- [ ] Use parameterized queries
- [ ] Log security events
- [ ] Test authentication/authorization
- [ ] Review error messages

### Deployment
- [ ] Change SECRET_KEY
- [ ] Use PostgreSQL (not SQLite)
- [ ] Enable HTTPS with valid certificate
- [ ] Configure CORS properly
- [ ] Enable rate limiting
- [ ] Set up monitoring
- [ ] Configure backups
- [ ] Enable audit logging
- [ ] Use secrets manager
- [ ] Regular security updates

### Operations
- [ ] Monitor logs regularly
- [ ] Review audit trails
- [ ] Update dependencies
- [ ] Patch vulnerabilities
- [ ] Conduct security audits
- [ ] Test disaster recovery
- [ ] Review access controls
- [ ] Rotate secrets periodically

## References

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [PCI DSS Compliance](https://www.pcisecuritystandards.org/)
- [JWT Best Practices](https://tools.ietf.org/html/rfc8725)
- [FastAPI Security](https://fastapi.tiangolo.com/tutorial/security/)
- [SQLAlchemy Security](https://docs.sqlalchemy.org/en/14/faq/security.html)
