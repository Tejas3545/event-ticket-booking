"""Auth endpoints: register and login. Both return a bearer token."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import User
from ..schemas import LoginIn, RegisterIn, TokenOut, UserOut
from ..security import create_access_token
from ..services.user_service import UserService

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _token_response(user: User) -> TokenOut:
    return TokenOut(access_token=create_access_token(user.id), user=UserOut.model_validate(user))


@router.post("/register", status_code=201, response_model=TokenOut)
def register(data: RegisterIn, db: Session = Depends(get_db)):
    return _token_response(UserService(db).register(data))


@router.post("/login", response_model=TokenOut)
def login(data: LoginIn, db: Session = Depends(get_db)):
    return _token_response(UserService(db).authenticate(data.email, data.password))
