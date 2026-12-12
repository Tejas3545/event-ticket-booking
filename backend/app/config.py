"""Runtime settings, read from environment variables with development defaults."""
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./event_tickets.db")
JWT_SECRET = os.getenv("JWT_SECRET", "dev-only-change-me-to-a-32-plus-byte-secret")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "1440"))

# Optional bootstrap admin account, created at startup when both are set.
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")

CORS_ORIGINS = ["http://localhost:5173"]
