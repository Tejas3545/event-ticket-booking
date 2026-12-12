"""Event CRUD, search and seat management, including admin-only rules."""
from helpers import auth_headers, days_from_now, event_payload


def test_protected_endpoint_requires_token(client):
    assert client.get("/api/events").status_code == 401


def test_protected_endpoint_rejects_invalid_token(client):
    response = client.get("/api/events", headers=auth_headers("not-a-real-token"))

    assert response.status_code == 401


def test_admin_creates_event(client, admin):
    response = client.post("/api/events", json=event_payload(), headers=admin)

    assert response.status_code == 201
    body = response.json()
    assert body["id"]
    assert body["event_code"] == "CON-001"
    assert body["seats_available"] == 100


def test_regular_user_cannot_create_event(client, make_user):
    response = client.post("/api/events", json=event_payload(), headers=make_user())

    assert response.status_code == 403


def test_duplicate_event_code_is_rejected(client, make_event, admin):
    make_event(event_code="DUP-1")

    response = client.post("/api/events", json=event_payload(event_code="DUP-1"), headers=admin)

    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]


def test_list_shows_only_upcoming_events_soonest_first(client, make_event, make_user):
    make_event(event_code="LATER", event_datetime=days_from_now(10))
    make_event(event_code="SOON", event_datetime=days_from_now(2))
    make_event(event_code="PAST", event_datetime=days_from_now(-1))

    response = client.get("/api/events", headers=make_user())

    assert [e["event_code"] for e in response.json()] == ["SOON", "LATER"]


def test_search_filters_by_name_venue_and_category(client, make_event, make_user):
    make_event(event_code="A", name="Rock Night", venue="Main Hall", category="concert")
    make_event(event_code="B", name="Tech Summit", venue="Convention Centre", category="conference")
    make_event(event_code="C", name="Finals Day", venue="Stadium Arena", category="sports")
    headers = make_user()

    by_name = client.get("/api/events/search", params={"name": "rock"}, headers=headers)
    by_venue = client.get("/api/events/search", params={"venue": "centre"}, headers=headers)
    by_category = client.get("/api/events/search", params={"category": "sports"}, headers=headers)

    assert [e["event_code"] for e in by_name.json()] == ["A"]
    assert [e["event_code"] for e in by_venue.json()] == ["B"]
    assert [e["event_code"] for e in by_category.json()] == ["C"]


def test_search_filters_by_price_range(client, make_event, make_user):
    make_event(event_code="CHEAP", ticket_price=10)
    make_event(event_code="MID", ticket_price=50)
    make_event(event_code="PRICEY", ticket_price=200)

    response = client.get(
        "/api/events/search", params={"min_price": 20, "max_price": 100}, headers=make_user()
    )

    assert [e["event_code"] for e in response.json()] == ["MID"]


def test_search_filters_by_date_range(client, make_event, make_user):
    make_event(event_code="EARLY", event_datetime=days_from_now(2))
    make_event(event_code="MIDDLE", event_datetime=days_from_now(10))
    make_event(event_code="LATE", event_datetime=days_from_now(30))

    response = client.get(
        "/api/events/search",
        params={"date_from": days_from_now(5), "date_to": days_from_now(20)},
        headers=make_user(),
    )

    assert [e["event_code"] for e in response.json()] == ["MIDDLE"]


def test_admin_updates_only_sent_fields(client, make_event, admin):
    event = make_event(name="Old Name", ticket_price=50)

    response = client.put(
        f"/api/events/{event['id']}", json={"ticket_price": 75, "seats_available": 5}, headers=admin
    )

    body = response.json()
    assert response.status_code == 200
    assert body["ticket_price"] == 75
    assert body["seats_available"] == 5
    assert body["name"] == "Old Name"


def test_update_rejects_code_used_by_another_event(client, make_event, admin):
    make_event(event_code="TAKEN")
    other = make_event(event_code="OTHER")

    response = client.put(
        f"/api/events/{other['id']}", json={"event_code": "TAKEN"}, headers=admin
    )

    assert response.status_code == 409


def test_update_keeping_own_code_is_allowed(client, make_event, admin):
    event = make_event(event_code="MINE")

    response = client.put(
        f"/api/events/{event['id']}", json={"event_code": "MINE", "name": "Renamed"}, headers=admin
    )

    assert response.status_code == 200


def test_update_rejects_null_for_required_field(client, make_event, admin):
    event = make_event()

    response = client.put(f"/api/events/{event['id']}", json={"name": None}, headers=admin)

    assert response.status_code == 422


def test_update_unknown_event_is_not_found(client, admin):
    response = client.put("/api/events/9999", json={"name": "Ghost"}, headers=admin)

    assert response.status_code == 404


def test_regular_user_cannot_update_event(client, make_event, make_user):
    event = make_event()

    response = client.put(f"/api/events/{event['id']}", json={"name": "Hack"}, headers=make_user())

    assert response.status_code == 403


def test_admin_deletes_event(client, make_event, admin):
    event = make_event()

    response = client.delete(f"/api/events/{event['id']}", headers=admin)

    assert response.status_code == 204
    after = client.post(f"/api/events/{event['id']}/add-seats", json={"seats": 1}, headers=admin)
    assert after.status_code == 404


def test_deleted_event_no_longer_listed(client, make_event, admin, make_user):
    event = make_event()
    client.delete(f"/api/events/{event['id']}", headers=admin)

    response = client.get("/api/events", headers=make_user())

    assert response.json() == []


def test_regular_user_cannot_delete_event(client, make_event, make_user):
    event = make_event()

    response = client.delete(f"/api/events/{event['id']}", headers=make_user())

    assert response.status_code == 403


def test_admin_adds_seats(client, make_event, admin):
    event = make_event(seats_available=100)

    response = client.post(f"/api/events/{event['id']}/add-seats", json={"seats": 50}, headers=admin)

    assert response.status_code == 200
    assert response.json()["seats_available"] == 150


def test_add_seats_rejects_zero(client, make_event, admin):
    event = make_event()

    response = client.post(f"/api/events/{event['id']}/add-seats", json={"seats": 0}, headers=admin)

    assert response.status_code == 422


def test_regular_user_cannot_add_seats(client, make_event, make_user):
    event = make_event()

    response = client.post(
        f"/api/events/{event['id']}/add-seats", json={"seats": 50}, headers=make_user()
    )

    assert response.status_code == 403
