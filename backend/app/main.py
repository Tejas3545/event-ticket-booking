"""Application factory: wires routers, CORS, error mapping and startup tasks."""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from . import models  # noqa: F401  (registers ORM tables before create_all)
from .config import ADMIN_EMAIL, ADMIN_PASSWORD, CORS_ORIGINS
from .database import Base, SessionLocal, engine
from .errors import BusinessError
from .routers import auth, bookings, events
from .services.user_service import UserService


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    if ADMIN_EMAIL and ADMIN_PASSWORD:
        with SessionLocal() as db:
            UserService(db).ensure_admin(ADMIN_EMAIL, ADMIN_PASSWORD)
    yield


def create_app() -> FastAPI:
    app = FastAPI(title="Event Ticket Booking API", version="1.0.0", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=CORS_ORIGINS,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    for router in (auth.router, events.router, bookings.router):
        app.include_router(router)

    @app.exception_handler(BusinessError)
    async def _business_error_handler(_request: Request, exc: BusinessError):
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})

    return app


app = create_app()
