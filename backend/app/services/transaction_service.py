from sqlalchemy.orm import Session
from app.models.transaction import Transaction, TransactionType, TransactionStatus, LedgerEntry
from app.models.account import Account
from app.security.encryption import hash_entry
from fastapi import HTTPException, status
from datetime import datetime
import uuid

def create_ledger_entry(
    db: Session,
    transaction_id: int,
    account_id: int,
    debit: float = 0.0,
    credit: float = 0.0,
    previous_hash: str = None
) -> LedgerEntry:
    """Create double-entry ledger entry with tamper detection"""
    entry_hash = hash_entry(debit, credit, account_id, previous_hash)
    
    entry = LedgerEntry(
        transaction_id=transaction_id,
        account_id=account_id,
        debit=debit,
        credit=credit,
        entry_hash=entry_hash,
        previous_hash=previous_hash
    )
    db.add(entry)
    return entry

def deposit(db: Session, account_id: int, amount: float, description: str = None) -> Transaction:
    """Process deposit transaction"""
    if amount <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Amount must be positive"
        )
    
    account = db.query(Account).filter(Account.id == account_id).first()
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )
    
    transaction = Transaction(
        transaction_id=f"DEP-{uuid.uuid4().hex[:12].upper()}",
        account_id=account_id,
        transaction_type=TransactionType.DEPOSIT,
        amount=amount,
        description=description or "Deposit",
        status=TransactionStatus.PENDING
    )
    db.add(transaction)
    db.flush()
    
    # Double-entry: Credit to account
    create_ledger_entry(db, transaction.id, account_id, credit=amount)
    
    # Update balance
    account.balance += amount
    transaction.status = TransactionStatus.COMPLETED
    transaction.completed_at = datetime.utcnow()
    
    db.commit()
    db.refresh(transaction)
    return transaction

def withdrawal(db: Session, account_id: int, amount: float, description: str = None) -> Transaction:
    """Process withdrawal transaction"""
    if amount <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Amount must be positive"
        )
    
    account = db.query(Account).filter(Account.id == account_id).first()
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )
    
    if account.balance < amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Insufficient funds"
        )
    
    transaction = Transaction(
        transaction_id=f"WTH-{uuid.uuid4().hex[:12].upper()}",
        account_id=account_id,
        transaction_type=TransactionType.WITHDRAWAL,
        amount=amount,
        description=description or "Withdrawal",
        status=TransactionStatus.PENDING
    )
    db.add(transaction)
    db.flush()
    
    # Double-entry: Debit from account
    create_ledger_entry(db, transaction.id, account_id, debit=amount)
    
    # Update balance
    account.balance -= amount
    transaction.status = TransactionStatus.COMPLETED
    transaction.completed_at = datetime.utcnow()
    
    db.commit()
    db.refresh(transaction)
    return transaction

def transfer(db: Session, from_account_id: int, to_account_id: int, 
             amount: float, description: str = None) -> Transaction:
    """Process transfer between accounts"""
    if amount <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Amount must be positive"
        )
    
    from_account = db.query(Account).filter(Account.id == from_account_id).first()
    to_account = db.query(Account).filter(Account.id == to_account_id).first()
    
    if not from_account or not to_account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="One or both accounts not found"
        )
    
    if from_account.balance < amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Insufficient funds"
        )
    
    transaction = Transaction(
        transaction_id=f"TRF-{uuid.uuid4().hex[:12].upper()}",
        account_id=from_account_id,
        transaction_type=TransactionType.TRANSFER,
        amount=amount,
        description=description or f"Transfer to {to_account.account_number}",
        related_account_id=to_account_id,
        status=TransactionStatus.PENDING
    )
    db.add(transaction)
    db.flush()
    
    # Double-entry: Debit from source, credit to destination
    create_ledger_entry(db, transaction.id, from_account_id, debit=amount)
    create_ledger_entry(db, transaction.id, to_account_id, credit=amount)
    
    # Update balances
    from_account.balance -= amount
    to_account.balance += amount
    transaction.status = TransactionStatus.COMPLETED
    transaction.completed_at = datetime.utcnow()
    
    db.commit()
    db.refresh(transaction)
    return transaction

def get_account_transactions(db: Session, account_id: int, limit: int = 50) -> list[Transaction]:
    """Get transaction history for account"""
    return db.query(Transaction).filter(
        Transaction.account_id == account_id
    ).order_by(Transaction.created_at.desc()).limit(limit).all()

def get_ledger_entries(db: Session, account_id: int, limit: int = 100) -> list[LedgerEntry]:
    """Get ledger entries for account (audit trail)"""
    return db.query(LedgerEntry).filter(
        LedgerEntry.account_id == account_id
    ).order_by(LedgerEntry.created_at.desc()).limit(limit).all()
