"""T05 field validation shared by routes, not by frontend mock data."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictInt,
    StringConstraints,
    field_validator,
    model_validator,
)

Title = Annotated[
    str,
    StringConstraints(strict=True, strip_whitespace=True, min_length=1, max_length=200),
]
Question = Annotated[
    str,
    StringConstraints(
        strict=True, strip_whitespace=True, min_length=1, max_length=10000
    ),
]
Description = Annotated[str, StringConstraints(strict=True, max_length=10000)]
Category = Annotated[
    str,
    StringConstraints(strict=True, strip_whitespace=True, min_length=1, max_length=80),
]
SourceRef = Annotated[
    str,
    StringConstraints(strict=True, strip_whitespace=True, min_length=1, max_length=500),
]
SourceNote = Annotated[
    str,
    StringConstraints(
        strict=True, strip_whitespace=True, min_length=1, max_length=2000
    ),
]
CvatUrl = Annotated[
    str,
    StringConstraints(
        strict=True, strip_whitespace=True, min_length=1, max_length=2048
    ),
]
PositiveId = Annotated[StrictInt, Field(gt=0)]


def normalized_tags(value):
    if not isinstance(value, list) or any(not isinstance(tag, str) for tag in value):
        raise ValueError("tags phải là danh sách chuỗi.")
    tags = list(dict.fromkeys(tag.strip().lower() for tag in value))
    if len(tags) > 10 or any(not tag or len(tag) > 40 for tag in tags):
        raise ValueError("Tối đa 10 tag, mỗi tag từ 1 đến 40 ký tự.")
    return tags


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class CaseMetadata(StrictModel):
    project_id: PositiveId
    title: Title
    question: Question
    description: Description = ""
    category: Category | None = None
    tags: list[str] = Field(default_factory=list)
    cvat_url: CvatUrl | None = None
    image_source_ref: SourceRef
    image_source_note: SourceNote

    _tags = field_validator("tags", mode="before")(normalized_tags)


class CasePatch(StrictModel):
    expected_version: PositiveId
    title: Title | None = None
    question: Question | None = None
    description: Description | None = None
    category: Category | None = None
    tags: list[str] | None = None
    cvat_url: CvatUrl | None = None

    _tags = field_validator("tags", mode="before")(normalized_tags)

    @model_validator(mode="after")
    def validate_changes(self):
        if not (self.model_fields_set - {"expected_version"}):
            raise ValueError("Cần ít nhất một trường nội dung để sửa.")
        for field in ("title", "question", "description", "tags"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} không được null.")
        return self


class AttachmentMetadata(StrictModel):
    expected_version: PositiveId
    image_source_ref: SourceRef
    image_source_note: SourceNote


class CaseFilters(StrictModel):
    q: Annotated[str, Field(max_length=200)] = ""
    project_id: Annotated[int, Field(gt=0)] | None = None
    category: Category | None = None
    tag: list[str] = Field(default_factory=list)
    status: list[Literal["open", "needs_info", "resolved", "rejected"]] = Field(
        default_factory=list
    )
    scope: Literal["all", "effective"] = "all"
    release_id: Annotated[int, Field(gt=0)] | None = None
    data_kind: Literal["demo", "operational", "pilot"] | None = None
    page: Annotated[int, Field(ge=1)] = 1
    page_size: Annotated[int, Field(ge=1, le=100)] = 20
    sort: Literal["created_at_desc", "created_at_asc", "updated_at_desc"] = (
        "created_at_desc"
    )

    _tags = field_validator("tag", mode="before")(normalized_tags)
