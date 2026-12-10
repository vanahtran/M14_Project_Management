"""Explicit local user provisioning; passwords are read privately from the terminal."""

import argparse
from getpass import getpass

from argon2 import PasswordHasher
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, OperationalError

from .config import Settings
from .db import make_engine, session_factory, transaction
from .models import User


def create_user(
    db, *, username: str, display_name: str, role: str, password: str
) -> int:
    if not username.strip() or username != username.strip() or len(username) > 64:
        raise ValueError(
            "Username must contain 1–64 characters without surrounding spaces."
        )
    if not display_name.strip() or len(display_name) > 120:
        raise ValueError("Display name must contain 1–120 characters.")
    if role not in {"annotator", "reviewer"}:
        raise ValueError("Role must be annotator or reviewer.")
    if not 12 <= len(password) <= 1024:
        raise ValueError("Password must contain 12–1024 characters.")
    if db.scalar(select(User.id).where(User.username == username)) is not None:
        raise ValueError("Username already exists; existing account was not changed.")
    password_hash = PasswordHasher().hash(password)
    with transaction(db):
        user = User(
            username=username,
            display_name=display_name.strip(),
            role=role,
            password_hash=password_hash,
            is_active=True,
        )
        db.add(user)
        db.flush()
        user_id = user.id
    return user_id


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--username", required=True)
    parser.add_argument("--display-name", required=True)
    parser.add_argument("--role", required=True, choices=["annotator", "reviewer"])
    args = parser.parse_args()
    password = getpass("Password (at least 12 characters): ")
    if password != getpass("Repeat password: "):
        parser.error("Passwords do not match.")
    engine = make_engine(Settings.from_env().database_url)
    try:
        with session_factory(engine)() as db:
            user_id = create_user(db, **vars(args), password=password)
    except ValueError as error:
        parser.error(str(error))
    except IntegrityError:
        parser.error(
            "Account conflicts with an existing user; nothing was overwritten."
        )
    except OperationalError:
        parser.error(
            "Database unavailable or not migrated; run alembic upgrade head first."
        )
    finally:
        engine.dispose()
    print(f"Created user {user_id}; no default password or account was installed.")


if __name__ == "__main__":
    main()
