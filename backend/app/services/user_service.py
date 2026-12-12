"""Account rules: registration, login and admin bootstrap."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..errors import BusinessError
from ..models import User
from ..schemas import RegisterIn
from ..security import hash_password, verify_password


class UserService:
    def __init__(self, db: Session):
        self.db = db

    def register(self, data: RegisterIn) -> User:
        email = data.email.lower()
        if self.find_by_email(email) is not None:
            raise BusinessError(409, "Email already registered")
        user = User(email=email, name=data.name, password_hash=hash_password(data.password))
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def authenticate(self, email: str, password: str) -> User:
        user = self.find_by_email(email.lower())
        if user is None or not verify_password(password, user.password_hash):
            # Same message for both cases so the response does not reveal which emails exist.
            raise BusinessError(401, "Invalid email or password")
        return user

    def ensure_admin(self, email: str, password: str) -> None:
        """Create the bootstrap admin account if it does not exist yet."""
        email = email.lower()
        if self.find_by_email(email) is None:
            self.db.add(
                User(
                    email=email,
                    name="Administrator",
                    password_hash=hash_password(password),
                    is_admin=True,
                )
            )
            self.db.commit()

    def find_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(User.email == email))
