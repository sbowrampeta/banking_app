from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.schemas.transaction import (
    DepositRequest, WithdrawalRequest, TransferRequest,
    TransactionResponse, LedgerEntryResponse
)
from app.services.transaction_service import (
    deposit, withdrawal, transfer,
    get_account_transactions, get_ledger_entries
)
from app.services.account_service import get_account_by_id

router = APIRouter(prefix="/transactions", tags=["transactions"])

# Temporary: Get user ID 1 for testing
def get_test_user(db: Session = Depends(get_db)) -> User:
    user = db.query(User).filter(User.id == 1).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.post("/{account_id}/deposit", response_model=TransactionResponse)
def deposit_funds(
    account_id: int,
    deposit_data: DepositRequest,
    current_user: User = Depends(get_test_user),
    db: Session = Depends(get_db)
):
    """Deposit funds to account"""
    account = get_account_by_id(db, account_id, current_user)
    transaction = deposit(db, account_id, deposit_data.amount, deposit_data.description)
    return transaction

@router.post("/{account_id}/withdraw", response_model=TransactionResponse)
def withdraw_funds(
    account_id: int,
    withdrawal_data: WithdrawalRequest,
    current_user: User = Depends(get_test_user),
    db: Session = Depends(get_db)
):
    """Withdraw funds from account"""
    account = get_account_by_id(db, account_id, current_user)
    transaction = withdrawal(db, account_id, withdrawal_data.amount, withdrawal_data.description)
    return transaction

@router.post("/{account_id}/transfer", response_model=TransactionResponse)
def transfer_funds(
    account_id: int,
    transfer_data: TransferRequest,
    current_user: User = Depends(get_test_user),
    db: Session = Depends(get_db)
):
    """Transfer funds between accounts"""
    from_account = get_account_by_id(db, account_id, current_user)
    transaction = transfer(
        db, account_id, transfer_data.to_account_id,
        transfer_data.amount, transfer_data.description
    )
    return transaction

@router.get("/{account_id}/history", response_model=list[TransactionResponse])
def get_transaction_history(
    account_id: int,
    limit: int = 50,
    current_user: User = Depends(get_test_user),
    db: Session = Depends(get_db)
):
    """Get transaction history for account"""
    account = get_account_by_id(db, account_id, current_user)
    transactions = get_account_transactions(db, account_id, limit)
    return transactions

@router.get("/{account_id}/ledger", response_model=list[LedgerEntryResponse])
def get_ledger(
    account_id: int,
    limit: int = 100,
    current_user: User = Depends(get_test_user),
    db: Session = Depends(get_db)
):
    """Get ledger entries (audit trail) for account"""
    account = get_account_by_id(db, account_id, current_user)
    entries = get_ledger_entries(db, account_id, limit)
    return entries
