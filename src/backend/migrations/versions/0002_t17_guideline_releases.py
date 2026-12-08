"""T17 guideline releases; additive upgrade preserves populated T09 databases."""

import sqlalchemy as sa
from alembic import op

revision = "0002_t17"
down_revision = "0001_t09"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "guideline_releases",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("projects.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("version_label", sa.String(40), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="draft"),
        sa.Column("row_version", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("change_reason", sa.Text(), nullable=False),
        sa.Column("guideline_markdown", sa.Text(), nullable=False),
        sa.Column("supersedes_release_id", sa.Integer()),
        sa.Column(
            "created_by",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("creator_name", sa.String(120), nullable=False),
        sa.Column("created_at", sa.String(24), nullable=False),
        sa.Column(
            "published_by", sa.Integer(), sa.ForeignKey("users.id", ondelete="RESTRICT")
        ),
        sa.Column("publisher_name", sa.String(120)),
        sa.Column("published_at", sa.String(24)),
        sa.UniqueConstraint("project_id", "version_label"),
        sa.UniqueConstraint("id", "project_id"),
        sa.ForeignKeyConstraint(
            ["supersedes_release_id", "project_id"],
            ["guideline_releases.id", "guideline_releases.project_id"],
            ondelete="RESTRICT",
        ),
        sa.CheckConstraint("status IN ('draft','published')", name="status"),
        sa.CheckConstraint("row_version > 0", name="version"),
        sa.CheckConstraint(
            "length(trim(version_label)) BETWEEN 1 AND 40", name="label"
        ),
        sa.CheckConstraint(
            "length(trim(change_reason)) BETWEEN 1 AND 10000", name="reason"
        ),
        sa.CheckConstraint(
            "length(guideline_markdown) BETWEEN 1 AND 100000", name="markdown"
        ),
        sa.CheckConstraint(
            "(status = 'draft' AND published_by IS NULL AND published_at IS NULL "
            "AND publisher_name IS NULL) OR (status = 'published' "
            "AND published_by IS NOT NULL AND published_at IS NOT NULL "
            "AND publisher_name IS NOT NULL)",
            name="publication",
        ),
    )
    op.create_index(
        "ix_guideline_releases_project_published",
        "guideline_releases",
        ["project_id", "published_at"],
    )
    op.create_table(
        "release_items",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("release_id", sa.Integer(), nullable=False),
        sa.Column("project_id", sa.Integer(), nullable=False),
        sa.Column("case_id", sa.Integer(), nullable=False),
        sa.Column("revision_id", sa.Integer(), nullable=False),
        sa.Column("snapshot_json", sa.JSON(), nullable=False),
        sa.Column("search_text", sa.Text(), nullable=False),
        sa.UniqueConstraint("release_id", "case_id"),
        sa.UniqueConstraint("id", "revision_id"),
        sa.ForeignKeyConstraint(
            ["release_id", "project_id"],
            ["guideline_releases.id", "guideline_releases.project_id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["case_id", "project_id"],
            ["edge_cases.id", "edge_cases.project_id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["revision_id", "case_id"],
            ["decision_revisions.id", "decision_revisions.case_id"],
            ondelete="RESTRICT",
        ),
    )
    op.create_index("ix_release_items_revision", "release_items", ["revision_id"])
    op.create_index("ix_release_items_case", "release_items", ["case_id"])
    # SQLite permits adding a nullable REFERENCES column without rebuilding the
    # referenced projects table (and without disabling foreign_keys).
    op.execute(
        "ALTER TABLE projects ADD COLUMN current_release_id INTEGER "
        "REFERENCES guideline_releases(id)"
    )
    op.create_index(
        "ix_projects_current_release_id", "projects", ["current_release_id"]
    )
    for event in ("INSERT", "UPDATE"):
        op.execute(f"""CREATE TRIGGER projects_current_release_{event.lower()}
            BEFORE {event} ON projects
            WHEN NEW.current_release_id IS NOT NULL AND NOT EXISTS (
                SELECT 1 FROM guideline_releases r WHERE r.id=NEW.current_release_id
                AND r.project_id=NEW.id AND r.status='published')
            BEGIN SELECT RAISE(ABORT, 'invalid current release'); END""")
    for event in ("UPDATE", "DELETE"):
        op.execute(f"""CREATE TRIGGER releases_immutable_{event.lower()}
            BEFORE {event} ON guideline_releases WHEN OLD.status='published'
            BEGIN SELECT RAISE(ABORT, 'immutable published release'); END""")
    for event in ("INSERT", "UPDATE", "DELETE"):
        conditions = []
        if event != "INSERT":
            conditions.append(
                "EXISTS (SELECT 1 FROM guideline_releases WHERE id=OLD.release_id AND status='published')"
            )
        if event != "DELETE":
            conditions.append(
                "EXISTS (SELECT 1 FROM guideline_releases WHERE id=NEW.release_id AND status='published')"
            )
        op.execute(f"""CREATE TRIGGER release_items_immutable_{event.lower()}
            BEFORE {event} ON release_items WHEN {" OR ".join(conditions)}
            BEGIN SELECT RAISE(ABORT, 'immutable published release item'); END""")


def downgrade():
    # Downgrade is deliberately guarded: never silently discard real releases.
    if op.get_bind().scalar(sa.text("SELECT count(*) FROM guideline_releases")):
        raise RuntimeError(
            "Cannot downgrade a database containing releases; restore a backup instead."
        )
    for event in ("insert", "update"):
        op.execute(f"DROP TRIGGER projects_current_release_{event}")
    for event in ("update", "delete"):
        op.execute(f"DROP TRIGGER releases_immutable_{event}")
    for event in ("insert", "update", "delete"):
        op.execute(f"DROP TRIGGER release_items_immutable_{event}")
    op.drop_index("ix_projects_current_release_id", table_name="projects")
    op.execute("ALTER TABLE projects DROP COLUMN current_release_id")
    op.drop_table("release_items")
    op.drop_table("guideline_releases")
