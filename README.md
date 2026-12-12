# Event Ticket Booking System

A full-stack event ticketing app built for the TDD kata. Users register, browse and search upcoming events, book tickets, and cancel bookings. Admins manage events and seat inventory.

- **Backend:** Python 3, FastAPI, SQLAlchemy, SQLite, JWT auth (PyJWT), pytest
- **Frontend:** React 18, Vite, Tailwind CSS v4, React Router

## Features

| Area | What it does |
|---|---|
| Auth | Register and log in. Passwords hashed with PBKDF2-SHA256. JWT bearer tokens (24 h by default). |
| Events | Admin creates, updates, deletes events and adds seats. Event codes are unique. |
| Browse | Dashboard lists upcoming events, soonest first. Search by name, venue, category, date range and price range. |
| Booking | Choose a ticket count. Seats drop atomically. Total price is locked at booking time. |
| Cancellation | Only the booking's owner can cancel, once, before the event starts. Seats are returned. |
| Admin console | Add, edit, delete events, add seats. Visible only to admin accounts. |

### Business rules

- Event codes are unique. Duplicates are rejected with `409`.
- Ticket count must be a whole number of at least 1 and must not exceed seats available. Otherwise `400` or `422`, and seats do not change.
- Events whose start time has passed cannot be booked (`409`).
- Each booking stores user, event, tickets, total price (price at booking × tickets), booking time, and status (`confirmed` / `cancelled`).
- Cancelling is allowed only by the booking's owner, only before the event starts, and only once. It returns the tickets to seats available.

## API

All times are ISO-8601. The API stores and compares them as UTC. Responses use naive UTC timestamps (no `Z`).

| Method | Path | Auth | Notes |
|---|---|---|---|
| POST | `/api/auth/register` | none | `{name, email, password}` → token + user |
| POST | `/api/auth/login` | none | `{email, password}` → token + user |
| GET | `/api/events` | user | Upcoming events |
| GET | `/api/events/search` | user | Query: `name`, `venue`, `category`, `date_from`, `date_to`, `min_price`, `max_price` |
| POST | `/api/events` | admin | Create event |
| PUT | `/api/events/{id}` | admin | Partial update |
| DELETE | `/api/events/{id}` | admin | Deletes the event and its bookings |
| POST | `/api/events/{id}/add-seats` | admin | `{"seats": 50}` |
| POST | `/api/events/{id}/book` | user | `{"tickets": 2}` |
| GET | `/api/bookings/me` | user | Your bookings |
| POST | `/api/bookings/{id}/cancel` | user (owner) | Cancel a booking |

Interactive docs are served at `http://localhost:8000/docs` while the backend runs.

## Running locally

Prerequisites: Python 3.11+, Node.js 18+.

### 1. Backend

```bash
cd backend
python -m venv .venv
# Windows (Git Bash / PowerShell): .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

# Optional but needed to use the admin console. Creates an admin account on startup.
export ADMIN_EMAIL=admin@example.com
export ADMIN_PASSWORD=change-me-now
# Optional: set your own JWT secret (at least 32 bytes).
export JWT_SECRET=replace-with-a-long-random-string

uvicorn app.main:app --reload --port 8000
```

On Windows PowerShell, use `$env:ADMIN_EMAIL="admin@example.com"` instead of `export`.

The database file `backend/event_tickets.db` is created automatically. Set `DATABASE_URL` to use another SQLite or PostgreSQL URL.

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Vite proxies `/api` to the backend on port 8000.

Production build: `npm run build` (output in `frontend/dist`).

### Running the tests

```bash
cd backend
pytest --cov=app --cov-report=term-missing
```

## Test report

Run on 2026-12-12 with Python 3.11.9 on Windows 11:

```
47 passed
TOTAL   413 statements   4 missed   99% coverage
```

Test modules:

- `tests/test_auth.py`: registration, login, duplicate and invalid input, token enforcement, admin seeding.
- `tests/test_events.py`: CRUD, admin-only rules, unique codes, upcoming-only listing, every search filter, seat addition.
- `tests/test_bookings.py`: seat accounting, price locking, ticket-count validation, sold-out and past-event blocks, ownership, double cancel, cancel after start.
- `tests/test_security.py`: password hashing and token handling.

Frontend: `npm run build` completes without errors. No automated UI tests were written.

## Design

Light, minimal layout. Warm off-white background, black text and buttons, hairline borders, square corners, no gradients or shadows. Headings use Georgia (serif); body text uses Helvetica Neue / Arial. The layout is responsive: the navigation collapses into a menu below 768 px, event cards go from one column (phones) to two (small tablets) to three (desktop), and admin rows stack on narrow screens. The layout was checked at 390 px and 1280 px wide with no horizontal overflow.

## Screenshots

| Page | Phone (390 px) | Desktop (1280 px) |
|---|---|---|
| Events | `docs/screenshots/mobile-events.png` | `docs/screenshots/desktop-events.png` |
| My Bookings | `docs/screenshots/mobile-bookings.png` | `docs/screenshots/desktop-bookings.png` |
| Admin | `docs/screenshots/mobile-admin.png` | `docs/screenshots/desktop-admin.png` |
| Log in | `docs/screenshots/mobile-login.png` | `docs/screenshots/desktop-login.png` |

## Project layout

```
backend/
  app/
    main.py            app factory, CORS, error mapping, admin bootstrap
    config.py          settings from environment variables
    database.py        engine and session
    models.py          User, Event, Booking
    schemas.py         request and response models
    security.py        password hashing and JWT
    deps.py            current-user and admin guards
    errors.py          BusinessError (maps to JSON responses)
    clock.py           UTC helpers
    services/          business rules (users, events, bookings)
    routers/           HTTP endpoints
  tests/               pytest suite
frontend/
  src/
    pages/             Dashboard, MyBookings, AdminPage, AuthPage
    components/        Navbar, EventCard, Notice
    api.js             fetch wrapper with token handling
    auth.jsx           auth context
    utils.js           date, money and form helpers
```

## My AI Usage

- **Tool used:** Claude Code (Anthropic's CLI, Claude model). I used it for the whole project, from reading the brief to writing code, tests and this README.
- **How I used it:**
  - Turned the PDF brief into a plan: stack choice, endpoint list, business rules.
  - Generated the backend skeleton (FastAPI app, SQLAlchemy models, Pydantic schemas, routers, services) and the React frontend.
  - Wrote the pytest suite from the business rules and ran it until it passed.
  - Ran a production build and a live smoke test through the Vite proxy.
  - Drafted this README.
- **What I checked:** the 47 backend tests (run after every backend change), a production build of the frontend, a live API check through the Vite proxy, and screenshots at 390 px and 1280 px with an overflow measurement. I checked the business rules in the brief against the code, but I did not do a full manual click-through of every UI flow in a browser.
- **Reflection:** AI cut the boilerplate time a lot, especially for schemas, routers and the React forms. The risk is accepting code that looks right but misses an edge case, so the tests were written against the brief's rules and run before the UI was trusted. The commit history is rebuilt in test-first order (see Known gaps), and the AI chat history is in `prompts/`.

## Known gaps

- **Commit history was rebuilt after the fact.** The code was written in one session, and the commits were then split into test-first steps: each feature has a commit with failing tests followed by a commit that makes them pass. The commit sequence follows the Red-Green pattern, but it is not a live record of the original work.
- **Frontend has no automated tests.** It was checked with a production build and screenshots only.
- **Admin event list:** shows only upcoming events, so past events cannot be edited from the console.
- **Frontend tests:** none written. Backend coverage is 99%.
- **Deployment:** not deployed. This is an optional item in the brief.
