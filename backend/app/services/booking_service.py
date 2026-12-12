"""Booking rules: ticket limits, past-event block, seat accounting and cancellation."""
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from ..clock import utc_now
from ..errors import BusinessError
from ..models import Booking, BookingStatus, Event, User
from .event_service import EventService


class BookingService:
    def __init__(self, db: Session):
        self.db = db

    def book(self, user: User, event_id: int, tickets: int) -> Booking:
        event = EventService(self.db).get(event_id)
        if event.event_datetime <= utc_now():
            raise BusinessError(409, "Event has already started")
        if event.seats_available == 0:
            raise BusinessError(400, "Event is sold out")
        if tickets > event.seats_available:
            raise BusinessError(400, f"Only {event.seats_available} seats available")

        # Conditional update: seats only drop if enough remain, so concurrent bookings cannot oversell.
        result = self.db.execute(
            update(Event)
            .where(Event.id == event.id, Event.seats_available >= tickets)
            .values(seats_available=Event.seats_available - tickets)
        )
        if result.rowcount == 0:
            self.db.rollback()
            raise BusinessError(409, "Not enough seats left, please try again")

        booking = Booking(
            user_id=user.id,
            event_id=event.id,
            tickets=tickets,
            total_price=round(event.ticket_price * tickets, 2),
            status=BookingStatus.CONFIRMED,
        )
        self.db.add(booking)
        self.db.commit()
        self.db.refresh(booking)
        return booking

    def cancel(self, user: User, booking_id: int) -> Booking:
        booking = self.db.get(Booking, booking_id)
        if booking is None:
            raise BusinessError(404, "Booking not found")
        if booking.user_id != user.id:
            raise BusinessError(403, "You can only cancel your own bookings")
        if booking.status == BookingStatus.CANCELLED:
            raise BusinessError(409, "Booking is already cancelled")
        if booking.event.event_datetime <= utc_now():
            raise BusinessError(409, "Event has already started, booking can no longer be cancelled")

        booking.status = BookingStatus.CANCELLED
        self.db.execute(
            update(Event)
            .where(Event.id == booking.event_id)
            .values(seats_available=Event.seats_available + booking.tickets)
        )
        self.db.commit()
        self.db.refresh(booking)
        return booking

    def list_for_user(self, user: User) -> list[Booking]:
        stmt = select(Booking).where(Booking.user_id == user.id).order_by(Booking.booked_at.desc())
        return list(self.db.scalars(stmt))
