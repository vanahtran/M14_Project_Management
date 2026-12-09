"""T09/T17 persistence and shared interfaces for auth, review, export and reuse."""

from __future__ import annotations

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    Float,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Integer,
    MetaData,
    String,
    Text,
    UniqueConstraint,
    true,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from .db import utc_now


class Base(DeclarativeBase):
    metadata = MetaData(
        naming_convention={
            "ix": "ix_%(table_name)s_%(column_0_name)s",
            "uq": "uq_%(table_name)s_%(column_0_name)s",
            "ck": "ck_%(table_name)s_%(constraint_name)s",
            "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
            "pk": "pk_%(table_name)s",
        }
    )


class User(Base):
    __tablename__ = "users"
    __table_args__ = (CheckConstraint("role IN ('annotator','reviewer')", name="role"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(64), unique=True)
    display_name: Mapped[str] = mapped_column(String(120))
    password_hash: Mapped[str] = mapped_column(Text)
    role: Mapped[str] = mapped_column(String(20))
    participant_code: Mapped[str | None] = mapped_column(String(40), unique=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="1")
    created_at: Mapped[str] = mapped_column(String(24), default=utc_now)


class UserSession(Base):
    __tablename__ = "sessions"
    __table_args__ = (CheckConstraint("expires_at > created_at", name="expiry"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), index=True
    )
    token_hash: Mapped[str] = mapped_column(Text, unique=True)
    csrf_token: Mapped[str] = mapped_column(Text)
    created_at: Mapped[str] = mapped_column(String(24), default=utc_now)
    expires_at: Mapped[str] = mapped_column(String(24))
    revoked_at: Mapped[str | None] = mapped_column(String(24))


class Project(Base):
    __tablename__ = "projects"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    description: Mapped[str] = mapped_column(Text, default="", server_default="")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="1")
    created_at: Mapped[str] = mapped_column(String(24), default=utc_now)
    current_release_id: Mapped[int | None] = mapped_column(
        ForeignKey("guideline_releases.id", use_alter=True),
        index=True,
    )


class EdgeCase(Base):
    __tablename__ = "edge_cases"
    __table_args__ = (
        CheckConstraint(
            "status IN ('open','needs_info','resolved','rejected')", name="status"
        ),
        CheckConstraint("row_version > 0", name="version"),
        CheckConstraint(
            "data_kind IN ('demo','operational','pilot')", name="data_kind"
        ),
        CheckConstraint(
            "length(trim(title)) > 0 AND length(title) <= 200", name="title"
        ),
        CheckConstraint(
            "length(trim(question)) > 0 AND length(question) <= 10000", name="question"
        ),
        UniqueConstraint("id", "project_id"),
        Index(
            "ix_edge_cases_project_status_created",
            "project_id",
            "status",
            "created_at",
            "id",
        ),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    case_code: Mapped[str] = mapped_column(String(40), unique=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="RESTRICT"), index=True
    )
    created_by: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), index=True
    )
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text, default="", server_default="")
    question: Mapped[str] = mapped_column(Text)
    category: Mapped[str | None] = mapped_column(String(80))
    tags: Mapped[list[str]] = mapped_column(JSON, default=list, server_default="[]")
    cvat_url: Mapped[str | None] = mapped_column(Text)
    source_scene_key: Mapped[str] = mapped_column(String(120))
    status: Mapped[str] = mapped_column(
        String(20), default="open", server_default="open"
    )
    row_version: Mapped[int] = mapped_column(Integer, default=1, server_default="1")
    reference_notes: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    import_metadata: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    data_kind: Mapped[str] = mapped_column(
        String(20), default="operational", server_default="operational"
    )
    search_text: Mapped[str] = mapped_column(Text)
    created_at: Mapped[str] = mapped_column(String(24), default=utc_now)
    updated_at: Mapped[str] = mapped_column(String(24), default=utc_now)
    first_decided_at: Mapped[str | None] = mapped_column(String(24))
    first_usable_at: Mapped[str | None] = mapped_column(String(24))


class Attachment(Base):
    __tablename__ = "attachments"
    __table_args__ = (
        CheckConstraint("mime_type IN ('image/jpeg','image/png')", name="mime"),
        CheckConstraint("size_bytes > 0 AND size_bytes <= 5242880", name="size"),
        CheckConstraint(
            "width > 0 AND height > 0 AND width * height <= 40000000", name="dimensions"
        ),
        CheckConstraint(
            "length(sha256) = 64 AND sha256 NOT GLOB '*[^0-9a-f]*'", name="hash"
        ),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    case_id: Mapped[int] = mapped_column(
        ForeignKey("edge_cases.id", ondelete="RESTRICT"), index=True
    )
    uploaded_by: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), index=True
    )
    storage_key: Mapped[str] = mapped_column(Text, unique=True)
    original_filename: Mapped[str] = mapped_column(String(255))
    mime_type: Mapped[str] = mapped_column(String(30))
    size_bytes: Mapped[int] = mapped_column(Integer)
    width: Mapped[int] = mapped_column(Integer)
    height: Mapped[int] = mapped_column(Integer)
    sha256: Mapped[str] = mapped_column(String(64))
    source_ref: Mapped[str] = mapped_column(String(500))
    source_note: Mapped[str] = mapped_column(Text)
    created_at: Mapped[str] = mapped_column(String(24), default=utc_now)


class ReviewEvent(Base):
    __tablename__ = "review_events"
    __table_args__ = (
        CheckConstraint("action IN ('approve','request_info','reject')", name="action"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    case_id: Mapped[int] = mapped_column(
        ForeignKey("edge_cases.id", ondelete="RESTRICT"), index=True
    )
    actor_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), index=True
    )
    action: Mapped[str] = mapped_column(String(20))
    reason: Mapped[str] = mapped_column(Text)
    from_status: Mapped[str] = mapped_column(String(20))
    to_status: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[str] = mapped_column(String(24), default=utc_now)


class DecisionRevision(Base):
    __tablename__ = "decision_revisions"
    __table_args__ = (
        CheckConstraint("revision_no > 0", name="revision"),
        UniqueConstraint("case_id", "revision_no"),
        UniqueConstraint("id", "case_id"),
        ForeignKeyConstraint(
            ["supersedes_revision_id", "case_id"],
            ["decision_revisions.id", "decision_revisions.case_id"],
            ondelete="RESTRICT",
        ),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    case_id: Mapped[int] = mapped_column(
        ForeignKey("edge_cases.id", ondelete="RESTRICT"), index=True
    )
    review_event_id: Mapped[int] = mapped_column(
        ForeignKey("review_events.id", ondelete="RESTRICT"), unique=True
    )
    revision_no: Mapped[int] = mapped_column(Integer)
    decision_text: Mapped[str] = mapped_column(Text)
    rationale: Mapped[str] = mapped_column(Text)
    guideline_ref: Mapped[str] = mapped_column(String(500))
    approved_by: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), index=True
    )
    approved_at: Mapped[str] = mapped_column(String(24), default=utc_now)
    supersedes_revision_id: Mapped[int | None] = mapped_column(Integer, unique=True)
    case_snapshot: Mapped[dict] = mapped_column(JSON)


class ActivityLog(Base):
    __tablename__ = "activity_logs"
    id: Mapped[int] = mapped_column(primary_key=True)
    actor_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), index=True
    )
    entity_type: Mapped[str] = mapped_column(String(40))
    entity_id: Mapped[int] = mapped_column(Integer)
    action: Mapped[str] = mapped_column(String(80))
    payload: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[str] = mapped_column(String(24), default=utc_now)


class GuidelineRelease(Base):
    __tablename__ = "guideline_releases"
    __table_args__ = (
        UniqueConstraint("project_id", "version_label"),
        UniqueConstraint("id", "project_id"),
        ForeignKeyConstraint(
            ["supersedes_release_id", "project_id"],
            ["guideline_releases.id", "guideline_releases.project_id"],
            ondelete="RESTRICT",
        ),
        CheckConstraint("status IN ('draft','published')", name="status"),
        CheckConstraint("row_version > 0", name="version"),
        CheckConstraint("length(trim(version_label)) BETWEEN 1 AND 40", name="label"),
        CheckConstraint(
            "length(trim(change_reason)) BETWEEN 1 AND 10000", name="reason"
        ),
        CheckConstraint(
            "length(guideline_markdown) BETWEEN 1 AND 100000", name="markdown"
        ),
        CheckConstraint(
            "(status = 'draft' AND published_by IS NULL AND published_at IS NULL "
            "AND publisher_name IS NULL) OR (status = 'published' "
            "AND published_by IS NOT NULL AND published_at IS NOT NULL "
            "AND publisher_name IS NOT NULL)",
            name="publication",
        ),
        Index("ix_guideline_releases_project_published", "project_id", "published_at"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="RESTRICT")
    )
    version_label: Mapped[str] = mapped_column(String(40))
    status: Mapped[str] = mapped_column(
        String(20), default="draft", server_default="draft"
    )
    row_version: Mapped[int] = mapped_column(Integer, default=1, server_default="1")
    change_reason: Mapped[str] = mapped_column(Text)
    guideline_markdown: Mapped[str] = mapped_column(Text)
    supersedes_release_id: Mapped[int | None] = mapped_column(Integer)
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"))
    creator_name: Mapped[str] = mapped_column(String(120))
    created_at: Mapped[str] = mapped_column(String(24), default=utc_now)
    published_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT")
    )
    publisher_name: Mapped[str | None] = mapped_column(String(120))
    published_at: Mapped[str | None] = mapped_column(String(24))


class ReleaseItem(Base):
    __tablename__ = "release_items"
    __table_args__ = (
        UniqueConstraint("release_id", "case_id"),
        UniqueConstraint("id", "revision_id"),
        ForeignKeyConstraint(
            ["release_id", "project_id"],
            ["guideline_releases.id", "guideline_releases.project_id"],
            ondelete="RESTRICT",
        ),
        ForeignKeyConstraint(
            ["case_id", "project_id"],
            ["edge_cases.id", "edge_cases.project_id"],
            ondelete="RESTRICT",
        ),
        ForeignKeyConstraint(
            ["revision_id", "case_id"],
            ["decision_revisions.id", "decision_revisions.case_id"],
            ondelete="RESTRICT",
        ),
        Index("ix_release_items_revision", "revision_id"),
        Index("ix_release_items_case", "case_id"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    release_id: Mapped[int] = mapped_column(Integer)
    project_id: Mapped[int] = mapped_column(Integer)
    case_id: Mapped[int] = mapped_column(Integer)
    revision_id: Mapped[int] = mapped_column(Integer)
    snapshot_json: Mapped[dict] = mapped_column(JSON)
    search_text: Mapped[str] = mapped_column(Text)


class AnswerAttempt(Base):
    __tablename__ = "answer_attempts"
    __table_args__ = (
        UniqueConstraint(
            "protocol_version",
            "phase",
            "participant_code",
            "question_key",
            "attempt_no",
        ),
        Index(
            "ix_answer_attempts_project_phase_kind",
            "project_id",
            "phase",
            "data_kind",
        ),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="RESTRICT")
    )
    recorded_by: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT")
    )
    participant_code: Mapped[str] = mapped_column(String(40))
    question_key: Mapped[str] = mapped_column(String(120))
    scene_key: Mapped[str] = mapped_column(String(120))
    phase: Mapped[str] = mapped_column(String(20))
    method: Mapped[str] = mapped_column(String(30))
    protocol_version: Mapped[str] = mapped_column(String(40))
    attempt_no: Mapped[int] = mapped_column(Integer, default=1, server_default="1")
    started_at: Mapped[str] = mapped_column(String(24))
    ended_at: Mapped[str | None] = mapped_column(String(24))
    elapsed_seconds: Mapped[float | None] = mapped_column(Float)
    timing_source: Mapped[str] = mapped_column(String(30))
    pause_seconds: Mapped[float] = mapped_column(
        Float, default=0.0, server_default="0"
    )
    outcome: Mapped[str] = mapped_column(String(20))
    is_correct: Mapped[bool | None] = mapped_column(Boolean)
    is_valid: Mapped[bool] = mapped_column(
        Boolean, default=True, server_default=true()
    )
    exclusion_reason: Mapped[str | None] = mapped_column(Text)
    answer_text: Mapped[str | None] = mapped_column(Text)
    note: Mapped[str | None] = mapped_column(Text)
    data_kind: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[str] = mapped_column(String(24), default=utc_now)


class ReuseEvent(Base):
    __tablename__ = "reuse_events"
    __table_args__ = (
        UniqueConstraint("user_id", "target_task_key", "revision_id"),
        ForeignKeyConstraint(
            ["release_item_id", "revision_id"],
            ["release_items.id", "release_items.revision_id"],
            ondelete="RESTRICT",
        ),
        Index("ix_reuse_events_revision_created", "revision_id", "created_at"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT")
    )
    release_item_id: Mapped[int] = mapped_column(
        ForeignKey("release_items.id", ondelete="RESTRICT")
    )
    revision_id: Mapped[int] = mapped_column(
        ForeignKey("decision_revisions.id", ondelete="RESTRICT")
    )
    attempt_id: Mapped[int | None] = mapped_column(
        ForeignKey("answer_attempts.id", ondelete="RESTRICT")
    )
    target_task_key: Mapped[str] = mapped_column(String(200))
    target_cvat_url: Mapped[str | None] = mapped_column(String(2048))
    scene_key: Mapped[str] = mapped_column(String(120))
    application_note: Mapped[str] = mapped_column(Text)
    data_kind: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[str] = mapped_column(String(24), default=utc_now)
