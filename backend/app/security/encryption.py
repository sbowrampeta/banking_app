from cryptography.fernet import Fernet
from app.config import get_settings
import hashlib
import json

settings = get_settings()

def hash_entry(debit: float, credit: float, account_id: int, previous_hash: str = None) -> str:
    """Create tamper-evident hash for ledger entry"""
    data = f"{debit}{credit}{account_id}{previous_hash or ''}"
    return hashlib.sha256(data.encode()).hexdigest()

def verify_entry_integrity(debit: float, credit: float, account_id: int, 
                          previous_hash: str, entry_hash: str) -> bool:
    """Verify ledger entry hasn't been tampered with"""
    calculated_hash = hash_entry(debit, credit, account_id, previous_hash)
    return calculated_hash == entry_hash
