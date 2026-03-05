from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from app.models.transaction import TransactionType, TransactionStatus

class TransactionBase(BaseModel):
    amount: float
    description: Optional[str] = None

class DepositRequest(TransactionBase):
    pass

class WithdrawalRequest(TransactionBase):
    pass

class TransferRequest(BaseModel):
    amount: float
    to_account_id: int
    description: Optional[str] = None

class TransactionResponse(BaseModel):
    id: int
    transaction_id: str
    account_id: int
    transaction_type: TransactionType
    amount: float
    status: TransactionStatus
    description: Optional[str]
    created_at: datetime
    completed_at: Optional[datetime]
    
    class Config:
        from_attributes = True

class LedgerEntryResponse(BaseModel):
    id: int
    transaction_id: int
    account_id: int
    debit: float
    credit: float
    entry_hash: str
    created_at: datetime
    
    class Config:
        from_attributes = True
