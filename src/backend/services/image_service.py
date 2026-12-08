"""Validate uploaded image bytes and keep filesystem/DB failures reversible."""

from __future__ import annotations

import hashlib
import io
import warnings
from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

from PIL import Image, UnidentifiedImageError
from starlette.datastructures import UploadFile

from ..config import Settings
from ..errors import ApiError


@dataclass(frozen=True)
class PreparedImage:
    data: bytes
    filename: str
    mime_type: str
    width: int
    height: int
    sha256: str


async def prepare_images(
    files: list[UploadFile], settings: Settings
) -> list[PreparedImage]:
    if not 1 <= len(files) <= settings.max_images:
        raise ApiError(
            422,
            "VALIDATION_ERROR",
            "Cần từ 1 đến 5 ảnh minh họa.",
            [{"field": "images", "message": "Chọn từ 1 đến 5 ảnh."}],
        )
    prepared = []
    for file in files:
        data = await file.read(settings.max_upload_bytes + 1)
        if len(data) > settings.max_upload_bytes:
            raise ApiError(413, "UPLOAD_TOO_LARGE", "Ảnh vượt quá giới hạn dung lượng.")
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", Image.DecompressionBombWarning)
                with Image.open(io.BytesIO(data)) as image:
                    fmt, (width, height) = image.format, image.size
                    if fmt not in {"JPEG", "PNG"}:
                        raise ApiError(
                            415, "UNSUPPORTED_MEDIA_TYPE", "Chỉ hỗ trợ ảnh JPEG và PNG."
                        )
                    if width * height > settings.max_image_pixels:
                        raise ApiError(
                            422, "INVALID_IMAGE", "Ảnh vượt giới hạn 40 triệu pixel."
                        )
                    image.verify()
                with Image.open(io.BytesIO(data)) as decoded:
                    decoded.load()
        except ApiError:
            raise
        except (
            UnidentifiedImageError,
            OSError,
            ValueError,
            SyntaxError,
            Image.DecompressionBombError,
            Image.DecompressionBombWarning,
        ):
            raise ApiError(
                422, "INVALID_IMAGE", "File không phải ảnh JPEG/PNG hợp lệ."
            ) from None
        mime = "image/jpeg" if fmt == "JPEG" else "image/png"
        if file.content_type != mime:
            raise ApiError(
                415,
                "UNSUPPORTED_MEDIA_TYPE",
                "Loại file khai báo không khớp nội dung ảnh.",
            )
        filename = (file.filename or "image").replace("\\", "/").split("/")[-1]
        filename = "".join(c for c in filename if c.isprintable())[:255] or "image"
        prepared.append(
            PreparedImage(
                data, filename, mime, width, height, hashlib.sha256(data).hexdigest()
            )
        )
    return prepared


def attachment_path(root: Path, storage_key: str) -> Path:
    path = (root / storage_key).resolve()
    if not path.is_relative_to(root.resolve()) or path == root.resolve():
        raise ApiError(404, "NOT_FOUND", "Không tìm thấy ảnh.")
    return path


class FileBatch:
    """Only ever removes newly created individual files within the upload root."""

    def __init__(self, root: Path):
        self.root = root.resolve()
        self.created: list[Path] = []

    def save(self, image: PreparedImage) -> str:
        self.root.mkdir(parents=True, exist_ok=True)
        key = uuid4().hex + (".jpg" if image.mime_type == "image/jpeg" else ".png")
        path = attachment_path(self.root, key)
        with path.open("xb") as target:
            self.created.append(path)
            target.write(image.data)
        return key

    def rollback(self) -> None:
        for path in self.created:
            if path.resolve().is_relative_to(self.root):
                path.unlink(missing_ok=True)
