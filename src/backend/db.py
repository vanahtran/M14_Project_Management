"""One SQLAlchemy session per request. Schema changes run through Alembic."""

from __future__ import annotations

import unicodedata
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import create_engine, event, update
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session, sessionmaker


def utc_now() -> str:
    return datetime.now(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def normalize_search(value: str) -> str:
    value = unicodedata.normalize("NFD", value.casefold().replace("đ", "d"))
    return " ".join("".join(c for c in value if not unicodedata.combining(c)).split())


def make_engine(database_url: str):
    url = make_url(database_url)
    if (
        url.get_backend_name() != "sqlite"
        or not url.database
        or url.database == ":memory:"
    ):
        raise ValueError("T09 requires a persistent SQLite database URL.")
    Path(url.database).expanduser().resolve().parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(url, connect_args={"check_same_thread": False, "timeout": 5})

    @event.listens_for(engine, "connect")
    def configure_sqlite(connection, _record):
        connection.create_function(
            "m14_normalize", 1, normalize_search, deterministic=True
        )
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA busy_timeout=5000")
        cursor.close()

    return engine


def session_factory(engine):
    return sessionmaker(bind=engine, expire_on_commit=False)


def get_db(request: Request):
    with request.app.state.session_factory() as session:
        yield session


@contextmanager
def transaction(session: Session):
    """Commit one service operation, including reads already made by dependencies."""
    try:
        yield session
        session.commit()
    except BaseException:
        session.rollback()
        raise


def advance_case_version(
    session: Session, case_id: int, expected_version: int, **values
) -> bool:
    """T10 can use this CAS in the same transaction as event/revision/audit inserts."""
    from .models import EdgeCase

    values.update(row_version=EdgeCase.row_version + 1, updated_at=utc_now())
    result = session.execute(
        update(EdgeCase)
        .where(EdgeCase.id == case_id, EdgeCase.row_version == expected_version)
        .values(**values)
        .execution_options(synchronize_session=False)
    )
    return result.rowcount == 1


# Import for FastAPI's runtime annotation resolution, without importing the app.
from fastapi import Request
