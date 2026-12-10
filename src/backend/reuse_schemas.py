"""Pydantic schemas for T20 reuse events and metrics."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ReuseEventCreateBody(BaseModel):
    model_config = ConfigDict(extra="forbid")

    release_item_id: int = Field(gt=0)
    revision_id: int = Field(gt=0)
    target_task_key: str = Field(min_length=1, max_length=200)
    target_cvat_url: str | None = Field(default=None, max_length=2048)
    scene_key: str = Field(min_length=1, max_length=120)
    application_note: str = Field(min_length=1, max_length=2000)
    attempt_id: int | None = Field(default=None, gt=0)

    @field_validator("target_task_key", "scene_key", "application_note")
    @classmethod
    def not_blank(cls, value: str) -> str:
        trimmed = value.strip()
        if not trimmed:
            raise ValueError("Trường này không được chỉ chứa khoảng trắng.")
        return trimmed

    @field_validator("target_cvat_url")
    @classmethod
    def clean_url(cls, value: str | None) -> str | None:
        if value is None:
            return None
        trimmed = value.strip()
        return trimmed or None
