"""Request and response schemas (Pydantic)."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator


class _Schema(BaseModel):
    # Strip stray whitespace from strings; allow building responses from ORM objects.
    model_config = ConfigDict(str_strip_whitespace=True, from_attributes=True)


# ---- Auth ----

class RegisterIn(_Schema):
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)
    name: str = Field(min_length=1, max_length=120)


class LoginIn(_Schema):
    email: EmailStr
    password: str


class UserOut(_Schema):
    id: int
    email: str
    name: str
    is_admin: bool


class TokenOut(_Schema):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---- Events ----

class EventIn(_Schema):
    event_code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=200)
    venue: str = Field(min_length=1, max_length=200)
    category: str = Field(min_length=1, max_length=50)
    event_datetime: datetime
    ticket_price: float = Field(ge=0)
    seats_available: int = Field(ge=0)


class EventUpdate(_Schema):
    """Partial update: only the fields that are sent are changed."""

    event_code: str | None = Field(default=None, min_length=1, max_length=50)
    name: str | None = Field(default=None, min_length=1, max_length=200)
    venue: str | None = Field(default=None, min_length=1, max_length=200)
    category: str | None = Field(default=None, min_length=1, max_length=50)
    event_datetime: datetime | None = None
    ticket_price: float | None = Field(default=None, ge=0)
    seats_available: int | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def _reject_explicit_nulls(self):
        nulls = [name for name in self.model_fields_set if getattr(self, name) is None]
        if nulls:
            raise ValueError(f"Fields cannot be null: {', '.join(sorted(nulls))}")
        return self


class EventOut(_Schema):
    id: int
    event_code: str
    name: str
    venue: str
    category: str
    event_datetime: datetime
    ticket_price: float
    seats_available: int


class AddSeatsIn(_Schema):
    seats: int = Field(ge=1)


# ---- Bookings ----

class BookIn(_Schema):
    tickets: int = Field(ge=1)


class BookingOut(_Schema):
    id: int
    user_id: int
    event_id: int
    tickets: int
    total_price: float
    booked_at: datetime
    status: str
    event: EventOut
