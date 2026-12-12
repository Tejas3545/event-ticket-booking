"""Booking rules: ticket limits, past events, seat accounting and cancellation."""
from datetime import datetime, timedelta, timezone

from app.clock import utc_now
from app.database import SessionLocal
from app.models import Event
from helpers import days_from_now


def _book(client, headers, event_id, tickets):
    return client.post(f"/api/events/{event_id}/book", json={"tickets": tickets}, headers=headers)


def _seats(client, headers, event_id):
    events = client.get("/api/events", headers=headers).json()
    return next(e["seats_available"] for e in events if e["id"] == event_id)


def _move_event_to_past(event_id):
    """Simulate time passing: the event started an hour ago."""
    with SessionLocal() as db:
        db.get(Event, event_id).event_datetime = utc_now() - timedelta(hours=1)
        db.commit()


def test_booking_reduces_seats_and_stores_total_price(client, make_event, make_user):
    event = make_event(ticket_price=50, seats_available=10)
    headers = make_user()

    response = _book(client, headers, event["id"], 2)

    assert response.status_code == 201
    body = response.json()
    assert body["tickets"] == 2
    assert body["total_price"] == 100.0
    assert body["status"] == "confirmed"
    assert body["event"]["name"] == event["name"]
    assert _seats(client, headers, event["id"]) == 8


def test_total_price_uses_price_at_booking_time(client, make_event, make_user, admin):
    event = make_event(ticket_price=50, seats_available=10)
    headers = make_user()
    client.put(f"/api/events/{event['id']}", json={"ticket_price": 999}, headers=admin)

    response = _book(client, headers, event["id"], 1)

    assert response.json()["total_price"] == 999.0


def test_zero_tickets_is_rejected_and_seats_unchanged(client, make_event, make_user):
    event = make_event(seats_available=10)
    headers = make_user()

    response = _book(client, headers, event["id"], 0)

    assert response.status_code == 422
    assert _seats(client, headers, event["id"]) == 10


def test_negative_tickets_is_rejected(client, make_event, make_user):
    event = make_event(seats_available=10)

    response = _book(client, make_user(), event["id"], -3)

    assert response.status_code == 422


def test_booking_more_than_available_is_rejected_and_seats_unchanged(client, make_event, make_user):
    event = make_event(seats_available=3)
    headers = make_user()

    response = _book(client, headers, event["id"], 5)

    assert response.status_code == 400
    assert response.json()["detail"] == "Only 3 seats available"
    assert _seats(client, headers, event["id"]) == 3


def test_sold_out_event_cannot_be_booked(client, make_event, make_user):
    event = make_event(seats_available=0)

    response = _book(client, make_user(), event["id"], 1)

    assert response.status_code == 400
    assert response.json()["detail"] == "Event is sold out"


def test_past_event_cannot_be_booked(client, make_event, make_user):
    event = make_event(event_datetime=days_from_now(-1), seats_available=10)

    response = _book(client, make_user(), event["id"], 1)

    assert response.status_code == 409
    assert response.json()["detail"] == "Event has already started"


def test_booking_unknown_event_is_not_found(client, make_user):
    response = _book(client, make_user(), 9999, 1)

    assert response.status_code == 404


def test_my_bookings_lists_only_own_bookings(client, make_event, make_user):
    event = make_event(seats_available=10)
    alice, bob = make_user(), make_user()
    _book(client, alice, event["id"], 1)
    _book(client, alice, event["id"], 2)
    _book(client, bob, event["id"], 4)

    response = client.get("/api/bookings/me", headers=alice)

    assert response.status_code == 200
    assert sorted(b["tickets"] for b in response.json()) == [1, 2]


def test_user_cancels_own_booking_and_seats_return(client, make_event, make_user):
    event = make_event(seats_available=10)
    headers = make_user()
    booking = _book(client, headers, event["id"], 4).json()

    response = client.post(f"/api/bookings/{booking['id']}/cancel", headers=headers)

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    assert _seats(client, headers, event["id"]) == 10


def test_booking_cannot_be_cancelled_twice(client, make_event, make_user):
    event = make_event(seats_available=10)
    headers = make_user()
    booking = _book(client, headers, event["id"], 1).json()
    client.post(f"/api/bookings/{booking['id']}/cancel", headers=headers)

    response = client.post(f"/api/bookings/{booking['id']}/cancel", headers=headers)

    assert response.status_code == 409
    assert _seats(client, headers, event["id"]) == 10


def test_user_cannot_cancel_someone_elses_booking(client, make_event, make_user):
    event = make_event(seats_available=10)
    owner, intruder = make_user(), make_user()
    booking = _book(client, owner, event["id"], 3).json()

    response = client.post(f"/api/bookings/{booking['id']}/cancel", headers=intruder)

    assert response.status_code == 403
    assert _seats(client, owner, event["id"]) == 7


def test_cancel_unknown_booking_is_not_found(client, make_user):
    response = client.post("/api/bookings/9999/cancel", headers=make_user())

    assert response.status_code == 404


def test_cannot_cancel_after_event_started(client, make_event, make_user):
    event = make_event(event_datetime=days_from_now(1), seats_available=10)
    headers = make_user()
    booking = _book(client, headers, event["id"], 2).json()
    _move_event_to_past(event["id"])

    response = client.post(f"/api/bookings/{booking['id']}/cancel", headers=headers)

    assert response.status_code == 409
    assert client.get("/api/bookings/me", headers=headers).json()[0]["status"] == "confirmed"
