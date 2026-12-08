"""T09 case data and shared review models

Revision ID: 0001_t09
Revises: none
"""

import sqlalchemy as sa
from alembic import op

revision = "0001_t09"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Initial schema reviewed against DATA_MODEL.md. No application create_all.
    op.create_table(
        "projects",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("description", sa.Text(), server_default="", nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default="1", nullable=False),
        sa.Column("created_at", sa.String(length=24), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_projects")),
        sa.UniqueConstraint("name", name=op.f("uq_projects_name")),
    )
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("username", sa.String(length=64), nullable=False),
        sa.Column("display_name", sa.String(length=120), nullable=False),
        sa.Column("password_hash", sa.Text(), nullable=False),
        sa.Column("role", sa.String(length=20), nullable=False),
        sa.Column("participant_code", sa.String(length=40), nullable=True),
        sa.Column("is_active", sa.Boolean(), server_default="1", nullable=False),
        sa.Column("created_at", sa.String(length=24), nullable=False),
        sa.CheckConstraint(
            "role IN ('annotator','reviewer')", name=op.f("ck_users_role")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_users")),
        sa.UniqueConstraint("participant_code", name=op.f("uq_users_participant_code")),
        sa.UniqueConstraint("username", name=op.f("uq_users_username")),
    )
    op.create_table(
        "activity_logs",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("actor_id", sa.Integer(), nullable=False),
        sa.Column("entity_type", sa.String(length=40), nullable=False),
        sa.Column("entity_id", sa.Integer(), nullable=False),
        sa.Column("action", sa.String(length=80), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.String(length=24), nullable=False),
        sa.ForeignKeyConstraint(
            ["actor_id"],
            ["users.id"],
            name=op.f("fk_activity_logs_actor_id_users"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_activity_logs")),
    )
    with op.batch_alter_table("activity_logs", schema=None) as batch_op:
        batch_op.create_index(
            batch_op.f("ix_activity_logs_actor_id"), ["actor_id"], unique=False
        )

    op.create_table(
        "edge_cases",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("case_code", sa.String(length=40), nullable=False),
        sa.Column("project_id", sa.Integer(), nullable=False),
        sa.Column("created_by", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), server_default="", nullable=False),
        sa.Column("question", sa.Text(), nullable=False),
        sa.Column("category", sa.String(length=80), nullable=True),
        sa.Column("tags", sa.JSON(), server_default="[]", nullable=False),
        sa.Column("cvat_url", sa.Text(), nullable=True),
        sa.Column("source_scene_key", sa.String(length=120), nullable=False),
        sa.Column(
            "status", sa.String(length=20), server_default="open", nullable=False
        ),
        sa.Column("row_version", sa.Integer(), server_default="1", nullable=False),
        sa.Column("reference_notes", sa.JSON(), nullable=True),
        sa.Column("import_metadata", sa.JSON(), nullable=True),
        sa.Column(
            "data_kind",
            sa.String(length=20),
            server_default="operational",
            nullable=False,
        ),
        sa.Column("search_text", sa.Text(), nullable=False),
        sa.Column("created_at", sa.String(length=24), nullable=False),
        sa.Column("updated_at", sa.String(length=24), nullable=False),
        sa.Column("first_decided_at", sa.String(length=24), nullable=True),
        sa.Column("first_usable_at", sa.String(length=24), nullable=True),
        sa.CheckConstraint(
            "data_kind IN ('demo','operational','pilot')",
            name=op.f("ck_edge_cases_data_kind"),
        ),
        sa.CheckConstraint(
            "status IN ('open','needs_info','resolved','rejected')",
            name=op.f("ck_edge_cases_status"),
        ),
        sa.CheckConstraint(
            "length(trim(question)) > 0 AND length(question) <= 10000",
            name=op.f("ck_edge_cases_question"),
        ),
        sa.CheckConstraint(
            "length(trim(title)) > 0 AND length(title) <= 200",
            name=op.f("ck_edge_cases_title"),
        ),
        sa.CheckConstraint("row_version > 0", name=op.f("ck_edge_cases_version")),
        sa.ForeignKeyConstraint(
            ["created_by"],
            ["users.id"],
            name=op.f("fk_edge_cases_created_by_users"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["project_id"],
            ["projects.id"],
            name=op.f("fk_edge_cases_project_id_projects"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_edge_cases")),
        sa.UniqueConstraint("case_code", name=op.f("uq_edge_cases_case_code")),
        sa.UniqueConstraint("id", "project_id", name=op.f("uq_edge_cases_id")),
    )
    with op.batch_alter_table("edge_cases", schema=None) as batch_op:
        batch_op.create_index(
            batch_op.f("ix_edge_cases_created_by"), ["created_by"], unique=False
        )
        batch_op.create_index(
            batch_op.f("ix_edge_cases_project_id"), ["project_id"], unique=False
        )
        batch_op.create_index(
            "ix_edge_cases_project_status_created",
            ["project_id", "status", "created_at", "id"],
            unique=False,
        )

    op.create_table(
        "sessions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("token_hash", sa.Text(), nullable=False),
        sa.Column("csrf_token", sa.Text(), nullable=False),
        sa.Column("created_at", sa.String(length=24), nullable=False),
        sa.Column("expires_at", sa.String(length=24), nullable=False),
        sa.Column("revoked_at", sa.String(length=24), nullable=True),
        sa.CheckConstraint("expires_at > created_at", name=op.f("ck_sessions_expiry")),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_sessions_user_id_users"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_sessions")),
        sa.UniqueConstraint("token_hash", name=op.f("uq_sessions_token_hash")),
    )
    with op.batch_alter_table("sessions", schema=None) as batch_op:
        batch_op.create_index(
            batch_op.f("ix_sessions_user_id"), ["user_id"], unique=False
        )

    op.create_table(
        "attachments",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("case_id", sa.Integer(), nullable=False),
        sa.Column("uploaded_by", sa.Integer(), nullable=False),
        sa.Column("storage_key", sa.Text(), nullable=False),
        sa.Column("original_filename", sa.String(length=255), nullable=False),
        sa.Column("mime_type", sa.String(length=30), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column("width", sa.Integer(), nullable=False),
        sa.Column("height", sa.Integer(), nullable=False),
        sa.Column("sha256", sa.String(length=64), nullable=False),
        sa.Column("source_ref", sa.String(length=500), nullable=False),
        sa.Column("source_note", sa.Text(), nullable=False),
        sa.Column("created_at", sa.String(length=24), nullable=False),
        sa.CheckConstraint(
            "length(sha256) = 64 AND sha256 NOT GLOB '*[^0-9a-f]*'",
            name=op.f("ck_attachments_hash"),
        ),
        sa.CheckConstraint(
            "mime_type IN ('image/jpeg','image/png')", name=op.f("ck_attachments_mime")
        ),
        sa.CheckConstraint(
            "size_bytes > 0 AND size_bytes <= 5242880", name=op.f("ck_attachments_size")
        ),
        sa.CheckConstraint(
            "width > 0 AND height > 0 AND width * height <= 40000000",
            name=op.f("ck_attachments_dimensions"),
        ),
        sa.ForeignKeyConstraint(
            ["case_id"],
            ["edge_cases.id"],
            name=op.f("fk_attachments_case_id_edge_cases"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["uploaded_by"],
            ["users.id"],
            name=op.f("fk_attachments_uploaded_by_users"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_attachments")),
        sa.UniqueConstraint("storage_key", name=op.f("uq_attachments_storage_key")),
    )
    with op.batch_alter_table("attachments", schema=None) as batch_op:
        batch_op.create_index(
            batch_op.f("ix_attachments_case_id"), ["case_id"], unique=False
        )
        batch_op.create_index(
            batch_op.f("ix_attachments_uploaded_by"), ["uploaded_by"], unique=False
        )

    op.create_table(
        "review_events",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("case_id", sa.Integer(), nullable=False),
        sa.Column("actor_id", sa.Integer(), nullable=False),
        sa.Column("action", sa.String(length=20), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("from_status", sa.String(length=20), nullable=False),
        sa.Column("to_status", sa.String(length=20), nullable=False),
        sa.Column("created_at", sa.String(length=24), nullable=False),
        sa.CheckConstraint(
            "action IN ('approve','request_info','reject')",
            name=op.f("ck_review_events_action"),
        ),
        sa.ForeignKeyConstraint(
            ["actor_id"],
            ["users.id"],
            name=op.f("fk_review_events_actor_id_users"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["case_id"],
            ["edge_cases.id"],
            name=op.f("fk_review_events_case_id_edge_cases"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_review_events")),
    )
    with op.batch_alter_table("review_events", schema=None) as batch_op:
        batch_op.create_index(
            batch_op.f("ix_review_events_actor_id"), ["actor_id"], unique=False
        )
        batch_op.create_index(
            batch_op.f("ix_review_events_case_id"), ["case_id"], unique=False
        )

    op.create_table(
        "decision_revisions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("case_id", sa.Integer(), nullable=False),
        sa.Column("review_event_id", sa.Integer(), nullable=False),
        sa.Column("revision_no", sa.Integer(), nullable=False),
        sa.Column("decision_text", sa.Text(), nullable=False),
        sa.Column("rationale", sa.Text(), nullable=False),
        sa.Column("guideline_ref", sa.String(length=500), nullable=False),
        sa.Column("approved_by", sa.Integer(), nullable=False),
        sa.Column("approved_at", sa.String(length=24), nullable=False),
        sa.Column("supersedes_revision_id", sa.Integer(), nullable=True),
        sa.Column("case_snapshot", sa.JSON(), nullable=False),
        sa.CheckConstraint(
            "revision_no > 0", name=op.f("ck_decision_revisions_revision")
        ),
        sa.ForeignKeyConstraint(
            ["approved_by"],
            ["users.id"],
            name=op.f("fk_decision_revisions_approved_by_users"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["case_id"],
            ["edge_cases.id"],
            name=op.f("fk_decision_revisions_case_id_edge_cases"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["review_event_id"],
            ["review_events.id"],
            name=op.f("fk_decision_revisions_review_event_id_review_events"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["supersedes_revision_id", "case_id"],
            ["decision_revisions.id", "decision_revisions.case_id"],
            name=op.f(
                "fk_decision_revisions_supersedes_revision_id_decision_revisions"
            ),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_decision_revisions")),
        sa.UniqueConstraint(
            "case_id", "revision_no", name=op.f("uq_decision_revisions_case_id")
        ),
        sa.UniqueConstraint("id", "case_id", name=op.f("uq_decision_revisions_id")),
        sa.UniqueConstraint(
            "review_event_id", name=op.f("uq_decision_revisions_review_event_id")
        ),
        sa.UniqueConstraint(
            "supersedes_revision_id",
            name=op.f("uq_decision_revisions_supersedes_revision_id"),
        ),
    )
    with op.batch_alter_table("decision_revisions", schema=None) as batch_op:
        batch_op.create_index(
            batch_op.f("ix_decision_revisions_approved_by"),
            ["approved_by"],
            unique=False,
        )
        batch_op.create_index(
            batch_op.f("ix_decision_revisions_case_id"), ["case_id"], unique=False
        )

    for table in ("decision_revisions", "review_events", "activity_logs"):
        for action in ("UPDATE", "DELETE"):
            op.execute(
                sa.text(
                    f"CREATE TRIGGER {table}_no_{action.lower()} BEFORE {action} ON {table} "
                    "BEGIN SELECT RAISE(ABORT, 'immutable history'); END"
                )
            )


def downgrade():
    # Destructive: only for disposable databases or a separately reviewed rollback.
    with op.batch_alter_table("decision_revisions", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_decision_revisions_case_id"))
        batch_op.drop_index(batch_op.f("ix_decision_revisions_approved_by"))

    op.drop_table("decision_revisions")
    with op.batch_alter_table("review_events", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_review_events_case_id"))
        batch_op.drop_index(batch_op.f("ix_review_events_actor_id"))

    op.drop_table("review_events")
    with op.batch_alter_table("attachments", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_attachments_uploaded_by"))
        batch_op.drop_index(batch_op.f("ix_attachments_case_id"))

    op.drop_table("attachments")
    with op.batch_alter_table("sessions", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_sessions_user_id"))

    op.drop_table("sessions")
    with op.batch_alter_table("edge_cases", schema=None) as batch_op:
        batch_op.drop_index("ix_edge_cases_project_status_created")
        batch_op.drop_index(batch_op.f("ix_edge_cases_project_id"))
        batch_op.drop_index(batch_op.f("ix_edge_cases_created_by"))

    op.drop_table("edge_cases")
    with op.batch_alter_table("activity_logs", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_activity_logs_actor_id"))

    op.drop_table("activity_logs")
    op.drop_table("users")
    op.drop_table("projects")
