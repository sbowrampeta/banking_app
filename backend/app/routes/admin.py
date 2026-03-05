from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, UserRole
from app.models.transaction import AuditLog
from app.security.auth import get_current_user, require_role
from app.services.interest_service import process_monthly_interest

router = APIRouter(prefix="/admin", tags=["admin"])

@router.post("/interest/process-monthly")
async def process_monthly_interest_endpoint(
    current_user: User = Depends(require_role(UserRole.ADMIN)),
    db: Session = Depends(get_db)
):
    """Process monthly interest for all accounts (Admin only)"""
    transactions = process_monthly_interest(db)
    return {
        "message": f"Processed interest for {len(transactions)} accounts",
        "transactions_count": len(transactions)
    }

@router.get("/audit-logs")
async def get_audit_logs(
    limit: int = 100,
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.AUDITOR)),
    db: Session = Depends(get_db)
):
    """Get audit logs (Admin/Auditor only)"""
    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit).all()
    return logs

@router.get("/users")
async def list_users(
    current_user: User = Depends(require_role(UserRole.ADMIN)),
    db: Session = Depends(get_db)
):
    """List all users (Admin only)"""
    users = db.query(User).all()
    return users

@router.patch("/users/{user_id}/deactivate")
async def deactivate_user(
    user_id: int,
    current_user: User = Depends(require_role(UserRole.ADMIN)),
    db: Session = Depends(get_db)
):
    """Deactivate user account (Admin only)"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user.is_active = False
    db.commit()
    return {"message": f"User {user.email} deactivated"}
