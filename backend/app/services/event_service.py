"""Event rules: unique codes, upcoming-only listings, search and seat management."""
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..clock import to_naive_utc, utc_now
from ..errors import BusinessError
from ..models import Event
from ..schemas import EventIn, EventUpdate


class EventService:
    def __init__(self, db: Session):
        self.db = db

    def create(self, data: EventIn) -> Event:
        self._ensure_code_free(data.event_code)
        fields = data.model_dump()
        fields["event_datetime"] = to_naive_utc(fields["event_datetime"])
        event = Event(**fields)
        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)
        return event

    def update(self, event_id: int, data: EventUpdate) -> Event:
        event = self.get(event_id)
        changes = data.model_dump(exclude_unset=True)
        if "event_code" in changes:
            self._ensure_code_free(changes["event_code"], exclude_id=event.id)
        if changes.get("event_datetime") is not None:
            changes["event_datetime"] = to_naive_utc(changes["event_datetime"])
        for field, value in changes.items():
            setattr(event, field, value)
        self.db.commit()
        self.db.refresh(event)
        return event

    def delete(self, event_id: int) -> None:
        event = self.get(event_id)
        self.db.delete(event)  # cascades to the event's bookings
        self.db.commit()

    def add_seats(self, event_id: int, seats: int) -> Event:
        event = self.get(event_id)
        event.seats_available += seats
        self.db.commit()
        self.db.refresh(event)
        return event

    def get(self, event_id: int) -> Event:
        event = self.db.get(Event, event_id)
        if event is None:
            raise BusinessError(404, "Event not found")
        return event

    def list_upcoming(self) -> list[Event]:
        return self.search()

    def search(
        self,
        *,
        name: str | None = None,
        venue: str | None = None,
        category: str | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
    ) -> list[Event]:
        """Upcoming events only, optionally narrowed by any combination of filters."""
        stmt = select(Event).where(Event.event_datetime >= utc_now())
        if name:
            stmt = stmt.where(Event.name.ilike(f"%{name}%"))
        if venue:
            stmt = stmt.where(Event.venue.ilike(f"%{venue}%"))
        if category:
            stmt = stmt.where(Event.category.ilike(category))
        if date_from is not None:
            stmt = stmt.where(Event.event_datetime >= to_naive_utc(date_from))
        if date_to is not None:
            stmt = stmt.where(Event.event_datetime <= to_naive_utc(date_to))
        if min_price is not None:
            stmt = stmt.where(Event.ticket_price >= min_price)
        if max_price is not None:
            stmt = stmt.where(Event.ticket_price <= max_price)
        return list(self.db.scalars(stmt.order_by(Event.event_datetime)))

    def _ensure_code_free(self, code: str, exclude_id: int | None = None) -> None:
        stmt = select(Event.id).where(Event.event_code == code)
        if exclude_id is not None:
            stmt = stmt.where(Event.id != exclude_id)
        if self.db.scalar(stmt) is not None:
            raise BusinessError(409, f"Event code '{code}' already exists")
