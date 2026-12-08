"""Configuration for the T09 data API; authentication is supplied by Văn."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit


@dataclass(frozen=True)
class Settings:
    database_url: str
    upload_dir: Path
    cvat_allowed_hosts: tuple[str, ...] = ("app.cvat.ai",)
    max_upload_bytes: int = 5 * 1024 * 1024
    max_images: int = 5
    max_image_pixels: int = 40_000_000
    app_origin: str | None = None

    def __post_init__(self):
        if self.app_origin is not None:
            origin = urlsplit(self.app_origin)
            if (
                origin.scheme not in {"http", "https"}
                or not origin.hostname
                or origin.username is not None
                or origin.password is not None
                or origin.path
                or origin.query
                or origin.fragment
            ):
                raise ValueError("APP_ORIGIN must be an HTTP(S) origin without a path.")
            # Validate the port as well as the host before accepting configuration.
            _ = origin.port

    @property
    def cookie_secure(self) -> bool:
        return bool(self.app_origin and urlsplit(self.app_origin).scheme == "https")

    @property
    def max_request_bytes(self) -> int:
        return self.max_upload_bytes * self.max_images + 128 * 1024

    @classmethod
    def from_env(cls) -> Settings:
        data_dir = (
            Path(os.environ.get("LOCALAPPDATA", str(Path.home() / ".local/share")))
            / "GuidelineHub"
        )
        return cls(
            database_url=os.environ.get(
                "DATABASE_URL", f"sqlite:///{(data_dir / 'm14.db').as_posix()}"
            ),
            upload_dir=Path(
                os.environ.get("UPLOAD_DIR", str(data_dir / "uploads"))
            ).resolve(),
            cvat_allowed_hosts=tuple(
                h.strip().lower()
                for h in os.environ.get("CVAT_ALLOWED_HOSTS", "app.cvat.ai").split(",")
                if h.strip()
            ),
            app_origin=os.environ.get("APP_ORIGIN") or None,
        )
