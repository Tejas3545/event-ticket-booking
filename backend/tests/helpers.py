"""Small builders shared by the test modules."""
from datetime import datetime, timedelta, timezone


def days_from_now(days: float) -> str:
    """ISO-8601 UTC timestamp relative to now. Negative values are in the past."""
    return (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()


def event_payload(**overrides) -> dict:
    """A valid event request body; override any field per test."""
    payload = {
        "event_code": "CON-001",
        "name": "Rock Night",
        "venue": "Main Hall",
        "category": "concert",
        "event_datetime": days_from_now(7),
        "ticket_price": 50.0,
        "seats_available": 100,
    }
    payload.update(overrides)
    return payload


def auth_headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}
