from sqlalchemy.orm import Session
from app.models.account import Account, AccountType
from app.models.user import User
from app.config import get_settings
from fastapi import HTTPException, status
import uuid

settings = get_settings()

def create_account(db: Session, user: User, account_type: AccountType) -> Account:
    """Create new account for user"""
    account_number = f"ACC-{uuid.uuid4().hex[:12].upper()}"
    
    interest_rate = (
        settings.savings_interest_rate 
        if account_type == AccountType.SAVINGS 
        else settings.checking_interest_rate
    )
    
    account = Account(
        account_number=account_number,
        account_type=account_type,
        owner_id=user.id,
        interest_rate=interest_rate
    )
    db.add(account)
    db.commit()
    db.refresh(account)
    return account

def get_user_accounts(db: Session, user: User) -> list[Account]:
    """Get all accounts for user"""
    return db.query(Account).filter(
        Account.owner_id == user.id,
        Account.is_active == True
    ).all()

def get_account_by_id(db: Session, account_id: int, user: User = None) -> Account:
    """Get account by ID, optionally verify ownership"""
    account = db.query(Account).filter(Account.id == account_id).first()
    
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )
    
    if user and account.owner_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    return account

def get_account_balance(db: Session, account_id: int) -> float:
    """Get current account balance"""
    account = db.query(Account).filter(Account.id == account_id).first()
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )
    return account.balance
