"""T20 reuse events and answer attempts tables."""

import sqlalchemy as sa
from alembic import op

revision = "0003_t20"
down_revision = "0002_t17"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "answer_attempts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("projects.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "recorded_by",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("participant_code", sa.String(40), nullable=False),
        sa.Column("question_key", sa.String(120), nullable=False),
        sa.Column("scene_key", sa.String(120), nullable=False),
        sa.Column("phase", sa.String(20), nullable=False),
        sa.Column("method", sa.String(30), nullable=False),
        sa.Column("protocol_version", sa.String(40), nullable=False),
        sa.Column("attempt_no", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("started_at", sa.String(24), nullable=False),
        sa.Column("ended_at", sa.String(24)),
        sa.Column("elapsed_seconds", sa.Float()),
        sa.Column("timing_source", sa.String(30), nullable=False),
        sa.Column("pause_seconds", sa.Float(), nullable=False, server_default="0"),
        sa.Column("outcome", sa.String(20), nullable=False),
        sa.Column("is_correct", sa.Boolean()),
        sa.Column("is_valid", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("exclusion_reason", sa.Text()),
        sa.Column("answer_text", sa.Text()),
        sa.Column("note", sa.Text()),
        sa.Column("data_kind", sa.String(20), nullable=False),
        sa.Column("created_at", sa.String(24), nullable=False),
        sa.UniqueConstraint(
            "protocol_version",
            "phase",
            "participant_code",
            "question_key",
            "attempt_no",
        ),
        sa.CheckConstraint("phase IN ('baseline','pilot')", name="attempt_phase"),
        sa.CheckConstraint(
            "method IN ('static_guideline','mentor','app')", name="attempt_method"
        ),
        sa.CheckConstraint("attempt_no > 0", name="attempt_no_pos"),
        sa.CheckConstraint(
            "elapsed_seconds IS NULL OR elapsed_seconds > 0", name="attempt_elapsed"
        ),
        sa.CheckConstraint(
            "timing_source IN ('server','manual_stopwatch')", name="attempt_timing"
        ),
        sa.CheckConstraint("pause_seconds >= 0", name="attempt_pause"),
        sa.CheckConstraint(
            "outcome IN ('in_progress','completed','timed_out','abandoned')",
            name="attempt_outcome",
        ),
        sa.CheckConstraint("data_kind IN ('demo','pilot')", name="attempt_data_kind"),
        sa.CheckConstraint(
            "is_valid = 1 OR (exclusion_reason IS NOT NULL AND length(trim(exclusion_reason)) > 0)",
            name="attempt_exclusion_reason",
        ),
    )
    op.create_index(
        "ix_answer_attempts_project_phase_kind",
        "answer_attempts",
        ["project_id", "phase", "data_kind"],
    )

    op.create_table(
        "reuse_events",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "release_item_id",
            sa.Integer(),
            sa.ForeignKey("release_items.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "revision_id",
            sa.Integer(),
            sa.ForeignKey("decision_revisions.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "attempt_id",
            sa.Integer(),
            sa.ForeignKey("answer_attempts.id", ondelete="RESTRICT"),
        ),
        sa.Column("target_task_key", sa.String(200), nullable=False),
        sa.Column("target_cvat_url", sa.String(2048)),
        sa.Column("scene_key", sa.String(120), nullable=False),
        sa.Column("application_note", sa.Text(), nullable=False),
        sa.Column("data_kind", sa.String(20), nullable=False),
        sa.Column("created_at", sa.String(24), nullable=False),
        sa.UniqueConstraint("user_id", "target_task_key", "revision_id"),
        sa.ForeignKeyConstraint(
            ["release_item_id", "revision_id"],
            ["release_items.id", "release_items.revision_id"],
            ondelete="RESTRICT",
        ),
        sa.CheckConstraint(
            "length(trim(target_task_key)) BETWEEN 1 AND 200", name="reuse_task_key"
        ),
        sa.CheckConstraint(
            "length(trim(scene_key)) BETWEEN 1 AND 120", name="reuse_scene_key"
        ),
        sa.CheckConstraint(
            "length(trim(application_note)) BETWEEN 1 AND 2000", name="reuse_note"
        ),
        sa.CheckConstraint(
            "data_kind IN ('operational','demo','pilot')", name="reuse_data_kind"
        ),
    )
    op.create_index(
        "ix_reuse_events_revision_created",
        "reuse_events",
        ["revision_id", "created_at"],
    )


def downgrade():
    op.drop_index("ix_reuse_events_revision_created", table_name="reuse_events")
    op.drop_table("reuse_events")
    op.drop_index(
        "ix_answer_attempts_project_phase_kind", table_name="answer_attempts"
    )
    op.drop_table("answer_attempts")
