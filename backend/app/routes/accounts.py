from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, UserRole
from app.schemas.account import AccountCreate, AccountResponse, AccountDetailResponse
from app.services.account_service import (
    create_account, get_user_accounts, get_account_by_id, get_account_balance
)

router = APIRouter(prefix="/accounts", tags=["accounts"])

# Temporary: Get user ID 1 for testing
def get_test_user(db: Session = Depends(get_db)) -> User:
    user = db.query(User).filter(User.id == 1).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.post("/", response_model=AccountResponse)
def create_new_account(
    account_data: AccountCreate,
    current_user: User = Depends(get_test_user),
    db: Session = Depends(get_db)
):
    """Create new account for current user"""
    account = create_account(db, current_user, account_data.account_type)
    return account

@router.get("/", response_model=list[AccountResponse])
def list_accounts(
    current_user: User = Depends(get_test_user),
    db: Session = Depends(get_db)
):
    """Get all accounts for current user"""
    accounts = get_user_accounts(db, current_user)
    return accounts

@router.get("/{account_id}", response_model=AccountDetailResponse)
def get_account(
    account_id: int,
    current_user: User = Depends(get_test_user),
    db: Session = Depends(get_db)
):
    """Get account details"""
    account = get_account_by_id(db, account_id, current_user)
    return account

@router.get("/{account_id}/balance")
def get_balance(
    account_id: int,
    current_user: User = Depends(get_test_user),
    db: Session = Depends(get_db)
):
    """Get account balance"""
    account = get_account_by_id(db, account_id, current_user)
    return {"account_id": account_id, "balance": account.balance}
