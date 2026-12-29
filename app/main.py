import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

import asyncpg
from fastapi import Depends, FastAPI, Query, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from .models import Card, CardType, CategoryCount
from .repository import CardRepository

log = logging.getLogger("uvicorn.error")
WEB = Path(__file__).resolve().parent.parent / "web"


@asynccontextmanager
async def lifespan(app: FastAPI):
    # min_size=0 connects on first use, so the page can report a database outage.
    async with asyncpg.create_pool(
        os.environ["DATABASE_URL"], min_size=0, max_size=5, timeout=5, command_timeout=10
    ) as pool:
        app.state.cards = CardRepository(pool)
        yield


app = FastAPI(title="Date Night", lifespan=lifespan)


def repository(request: Request) -> CardRepository:
    return request.app.state.cards


Repo = Annotated[CardRepository, Depends(repository)]


async def database_error(request: Request, exc: Exception) -> JSONResponse:
    log.error("Database error on %s: %s: %s", request.url.path, type(exc).__name__, exc)
    if isinstance(exc, asyncpg.UndefinedTableError):
        detail = "The card tables were not found in the database."
    elif isinstance(exc, asyncpg.InsufficientPrivilegeError):
        detail = "The database user is not allowed to read the card tables."
    else:
        detail = "The card database is unavailable."
    return JSONResponse({"detail": detail}, status_code=503)


for error in (asyncpg.PostgresError, asyncpg.InterfaceError, OSError, TimeoutError):
    app.add_exception_handler(error, database_error)


@app.get("/api/health")
async def health(cards: Repo) -> dict[str, str]:
    await cards.list_categories()
    return {"status": "ok"}


@app.get("/api/categories")
async def categories(cards: Repo) -> list[CategoryCount]:
    return await cards.list_categories()


@app.get("/api/cards/{card_type}")
async def list_cards(
    card_type: CardType,
    cards: Repo,
    category: Annotated[list[str] | None, Query()] = None,
) -> list[Card]:
    return await cards.list_cards(card_type, category)


app.mount("/", StaticFiles(directory=WEB, html=True))
