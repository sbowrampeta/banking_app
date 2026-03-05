from sqlalchemy.orm import Session
from app.models.transaction import AuditLog
from typing import Optional, Any
from datetime import datetime

def log_audit(
    db: Session,
    user_id: Optional[int],
    action: str,
    resource_type: str,
    resource_id: int,
    old_value: Optional[Any] = None,
    new_value: Optional[Any] = None,
    ip_address: Optional[str] = None
) -> AuditLog:
    """Create audit log entry"""
    audit_entry = AuditLog(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        old_value=str(old_value) if old_value else None,
        new_value=str(new_value) if new_value else None,
        ip_address=ip_address,
        created_at=datetime.utcnow()
    )
    db.add(audit_entry)
    db.commit()
    return audit_entry
