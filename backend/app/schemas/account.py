from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from app.models.account import AccountType

class AccountBase(BaseModel):
    account_type: AccountType

class AccountCreate(AccountBase):
    pass

class AccountResponse(AccountBase):
    id: int
    account_number: str
    balance: float
    interest_rate: float
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class AccountDetailResponse(AccountResponse):
    owner_id: int
    last_interest_accrual: datetime
