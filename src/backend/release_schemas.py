"""Strict T17 request bodies; immutable identifiers cannot be patched."""

from typing import Annotated

from pydantic import Field, StringConstraints, field_validator, model_validator

from .schemas import PositiveId, StrictModel

Reason = Annotated[
    str,
    StringConstraints(
        strict=True, strip_whitespace=True, min_length=1, max_length=10000
    ),
]
Markdown = Annotated[
    str, StringConstraints(strict=True, min_length=1, max_length=100000)
]
RevisionIds = Annotated[list[PositiveId], Field(max_length=1000)]


class ReleaseCreate(StrictModel):
    project_id: PositiveId
    version_label: Annotated[
        str,
        StringConstraints(
            strict=True, strip_whitespace=True, min_length=1, max_length=40
        ),
    ]
    change_reason: Reason
    guideline_markdown: Markdown
    supersedes_release_id: PositiveId | None = None
    revision_ids: RevisionIds

    @field_validator("revision_ids")
    @classmethod
    def unique_ids(cls, value):
        if value is None:
            return value
        if len(value) != len(set(value)):
            raise ValueError("revision_ids không được trùng.")
        return value


class ReleasePatch(StrictModel):
    expected_version: PositiveId
    change_reason: Reason | None = None
    guideline_markdown: Markdown | None = None
    revision_ids: RevisionIds | None = None

    _unique = field_validator("revision_ids")(ReleaseCreate.unique_ids.__func__)

    @model_validator(mode="after")
    def changes(self):
        fields = self.model_fields_set - {"expected_version"}
        if not fields or any(getattr(self, field) is None for field in fields):
            raise ValueError("Cần ít nhất một nội dung sửa, không nhận null.")
        return self


class ReleasePublish(StrictModel):
    expected_version: PositiveId
    expected_current_release_id: PositiveId | None
    acknowledged_removed_case_ids: RevisionIds = Field(default_factory=list)

    _unique = field_validator("acknowledged_removed_case_ids")(
        ReleaseCreate.unique_ids.__func__
    )
