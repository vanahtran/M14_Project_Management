"""T17/T18 adapter contract: all data must come from immutable snapshots."""
from typing import Any, Mapping, Protocol

from .export_service import AttachmentRef


class ExportRepository(Protocol):
    def get_release(self, release_id: int) -> Mapping[str, Any] | None:
        """Return ReleaseDetail with snapshot items; None only if not found."""
        ...

    def load_attachment(self, ref: AttachmentRef) -> bytes | None:
        """Read immutable bytes by attachment ID; never trust a client file path."""
        ...
