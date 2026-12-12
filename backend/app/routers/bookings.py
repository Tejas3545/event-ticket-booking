"""Booking endpoints. All require login; users can only cancel their own bookings."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import User
from ..schemas import BookIn, BookingOut
from ..services.booking_service import BookingService

router = APIRouter(tags=["bookings"])


@router.post("/api/events/{event_id}/book", status_code=201, response_model=BookingOut)
def book_tickets(
    event_id: int,
    data: BookIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return BookingService(db).book(user, event_id, data.tickets)


@router.get("/api/bookings/me", response_model=list[BookingOut])
def my_bookings(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return BookingService(db).list_for_user(user)


@router.post("/api/bookings/{booking_id}/cancel", response_model=BookingOut)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return BookingService(db).cancel(user, booking_id)
