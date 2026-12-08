"""Stable public error envelope; never serialize raw exception input or secrets."""

from __future__ import annotations


class ApiError(Exception):
    def __init__(
        self, status: int, code: str, message: str, fields: list[dict] | None = None
    ):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message
        self.fields = fields or []


def validation_error(exc, prefix: str = "") -> ApiError:
    fields = []
    for error in exc.errors():
        path = ".".join(str(part) for part in error["loc"] if part != "body")
        fields.append(
            {"field": ".".join(p for p in (prefix, path) if p), "message": error["msg"]}
        )
    return ApiError(422, "VALIDATION_ERROR", "Dữ liệu không hợp lệ.", fields)
