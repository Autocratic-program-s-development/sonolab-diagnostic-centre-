from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import get_current_staff, password_context
from app.database import get_db
from app.models import AuditLog, Staff, StaffRole
from app.schemas import CreateStaffRequest, StaffResponse, UpdateStaffRequest

router = APIRouter()


def require_admin(staff: Staff = Depends(get_current_staff)) -> Staff:
    if staff.role != StaffRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    return staff


def audit(db: Session, request: Request, admin_id: int, action: str, status_value: str = "success"):
    db.add(AuditLog(
        staff_id=admin_id,
        action=action,
        ip_address=request.client.host if request.client else None,
        status=status_value,
    ))


def staff_response(staff: Staff) -> StaffResponse:
    return StaffResponse(
        id=staff.id,
        name=staff.name,
        username=staff.username,
        role=staff.role,
        active=bool(staff.active),
        must_change_password=bool(staff.must_change_password),
    )


@router.get("/users", response_model=list[StaffResponse])
def list_users(
    db: Session = Depends(get_db),
    admin: Staff = Depends(require_admin),
):
    return [staff_response(user) for user in db.query(Staff).order_by(Staff.id).all()]


@router.post("/users", response_model=StaffResponse, status_code=status.HTTP_201_CREATED)
def create_user(
    payload: CreateStaffRequest,
    request: Request,
    db: Session = Depends(get_db),
    admin: Staff = Depends(require_admin),
):
    if db.query(Staff).filter(Staff.username == payload.username).first():
        raise HTTPException(status_code=409, detail="Username already exists")

    user = Staff(
        name=payload.name,
        username=payload.username,
        role=payload.role,
        password_hash=password_context.hash(payload.password),
        active=1,
        must_change_password=1,
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Username already exists")

    db.refresh(user)
    audit(db, request, admin.id, f"create_user:{user.username}")
    db.commit()
    return staff_response(user)


@router.patch("/users/{user_id}", response_model=StaffResponse)
def update_user(
    user_id: int,
    payload: UpdateStaffRequest,
    request: Request,
    db: Session = Depends(get_db),
    admin: Staff = Depends(require_admin),
):
    user = db.query(Staff).filter(Staff.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if payload.name is not None:
        user.name = payload.name
    if payload.role is not None:
        user.role = payload.role
    if payload.active is not None:
        if user.id == admin.id and payload.active is False:
            raise HTTPException(status_code=400, detail="You cannot disable your own account")
        user.active = int(payload.active)

    db.commit()
    db.refresh(user)
    audit(db, request, admin.id, f"update_user:{user.username}")
    db.commit()
    return staff_response(user)
