from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.config import JWT_ALGORITHM, JWT_EXPIRE_MINUTES, JWT_SECRET
from app.database import get_db
from app.models import Staff
from app.schemas import LoginRequest, StaffResponse

router = APIRouter()
security = HTTPBearer()
password_context = CryptContext(schemes=["argon2"], deprecated="auto")


def create_token(staff_id: int) -> str:
    expires = datetime.utcnow() + timedelta(minutes=JWT_EXPIRE_MINUTES)
    return jwt.encode(
        {"sub": str(staff_id), "exp": expires},
        JWT_SECRET,
        algorithm=JWT_ALGORITHM,
    )


def get_current_staff(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> Staff:
    try:
        payload = jwt.decode(
            credentials.credentials,
            JWT_SECRET,
            algorithms=[JWT_ALGORITHM],
        )
        staff_id = int(payload["sub"])
    except (JWTError, KeyError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session",
        )

    staff = db.query(Staff).filter(
        Staff.id == staff_id,
        Staff.active == 1,
    ).first()

    if not staff:
        raise HTTPException(status_code=401, detail="Staff account unavailable")

    return staff


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    staff = db.query(Staff).filter(
        Staff.username == payload.username,
        Staff.active == 1,
    ).first()

    if not staff or not password_context.verify(payload.password, staff.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    return {
        "access_token": create_token(staff.id),
        "token_type": "bearer",
    }


@router.get("/me", response_model=StaffResponse)
def me(staff: Staff = Depends(get_current_staff)):
    return staff
