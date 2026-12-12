"""Event endpoints. Reads need login; writes are admin-only."""
from datetime import datetime

from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user, require_admin
from ..models import User
from ..schemas import AddSeatsIn, EventIn, EventOut, EventUpdate
from ..services.event_service import EventService

router = APIRouter(prefix="/api/events", tags=["events"])


@router.get("", response_model=list[EventOut])
def list_events(db: Session = Depends(get_db), _user: User = Depends(get_current_user)):
    return EventService(db).list_upcoming()


@router.get("/search", response_model=list[EventOut])
def search_events(
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    db: Session = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    return EventService(db).search(
        name=name,
        venue=venue,
        category=category,
        date_from=date_from,
        date_to=date_to,
        min_price=min_price,
        max_price=max_price,
    )


@router.post("", status_code=201, response_model=EventOut)
def create_event(data: EventIn, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    return EventService(db).create(data)


@router.put("/{event_id}", response_model=EventOut)
def update_event(
    event_id: int,
    data: EventUpdate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    return EventService(db).update(event_id, data)


@router.delete("/{event_id}", status_code=204)
def delete_event(event_id: int, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    EventService(db).delete(event_id)
    return Response(status_code=204)


@router.post("/{event_id}/add-seats", response_model=EventOut)
def add_seats(
    event_id: int,
    data: AddSeatsIn,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    return EventService(db).add_seats(event_id, data.seats)
