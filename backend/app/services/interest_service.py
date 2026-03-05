from sqlalchemy.orm import Session
from app.models.account import Account
from app.models.transaction import Transaction, TransactionType, TransactionStatus, LedgerEntry
from app.services.transaction_service import create_ledger_entry
from datetime import datetime, timedelta
import uuid

def calculate_daily_interest(balance: float, annual_rate: float) -> float:
    """Calculate daily interest accrual"""
    daily_rate = annual_rate / 365 / 100
    return balance * daily_rate

def accrue_interest(db: Session, account: Account) -> float:
    """Accrue daily interest on account"""
    days_since_accrual = (datetime.utcnow() - account.last_interest_accrual).days
    
    if days_since_accrual < 1:
        return 0.0
    
    total_interest = 0.0
    for _ in range(days_since_accrual):
        daily_interest = calculate_daily_interest(account.balance, account.interest_rate)
        total_interest += daily_interest
    
    account.last_interest_accrual = datetime.utcnow()
    return total_interest

def credit_monthly_interest(db: Session, account: Account) -> Transaction:
    """Credit accumulated interest to account (monthly)"""
    # Calculate interest since last accrual
    interest_amount = accrue_interest(db, account)
    
    if interest_amount <= 0:
        return None
    
    transaction = Transaction(
        transaction_id=f"INT-{uuid.uuid4().hex[:12].upper()}",
        account_id=account.id,
        transaction_type=TransactionType.INTEREST,
        amount=interest_amount,
        description="Monthly interest credit",
        status=TransactionStatus.COMPLETED,
        completed_at=datetime.utcnow()
    )
    db.add(transaction)
    db.flush()
    
    # Double-entry: Credit interest to account
    create_ledger_entry(db, transaction.id, account.id, credit=interest_amount)
    
    # Update balance
    account.balance += interest_amount
    db.commit()
    db.refresh(transaction)
    
    return transaction

def process_monthly_interest(db: Session) -> list[Transaction]:
    """Process monthly interest for all active accounts"""
    accounts = db.query(Account).filter(Account.is_active == True).all()
    transactions = []
    
    for account in accounts:
        txn = credit_monthly_interest(db, account)
        if txn:
            transactions.append(txn)
    
    return transactions
