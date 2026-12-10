"""Concrete T18 export adapter over the T09/T17 SQLite models.

The adapter only exposes a published release detail built from immutable
snapshot rows. ``get_release`` verifies every attachment binding and byte hash
before the renderer is allowed to produce a file.
"""

from __future__ import annotations

import hashlib

from sqlalchemy.orm import Session

from ..models import Attachment, GuidelineRelease
from .export_service import AttachmentRef
from .image_service import attachment_path
from .release_service import (
    release_detail,
    release_items,
    verify_snapshot_sources,
)


class SQLiteExportRepository:
    def __init__(self, db: Session, settings):
        self.db = db
        self.settings = settings

    def get_release(self, release_id: int):
        release = self.db.get(GuidelineRelease, release_id)
        if release is None:
            return None
        detail = release_detail(self.db, release)
        if release.status != "published":
            # Let the shared renderer return the stable RELEASE_NOT_PUBLISHED
            # error instead of hiding the draft behind a generic 404.
            return detail
        verify_snapshot_sources(
            self.db, release_items(self.db, release.id), self.settings
        )
        return detail

    def load_attachment(self, ref: AttachmentRef) -> bytes | None:
        row = self.db.get(Attachment, ref.id)
        if row is None or row.sha256 != ref.sha256:
            return None
        try:
            data = attachment_path(
                self.settings.upload_dir, row.storage_key
            ).read_bytes()
        except OSError:
            return None
        if hashlib.sha256(data).hexdigest() != ref.sha256:
            return None
        return data
