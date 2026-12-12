"""Application entry point. Routers are added as features are implemented."""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from . import models  # noqa: F401  (registers ORM tables before create_all)
from .database import Base, engine


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Event Ticket Booking API", version="1.0.0", lifespan=lifespan)
