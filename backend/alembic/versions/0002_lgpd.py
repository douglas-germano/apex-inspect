from __future__ import annotations

"""LGPD: audit logs + consent/anonymization fields

Revision ID: 0002_lgpd
Revises: 0001_initial
Create Date: 2026-06-14 00:00:00
"""
from alembic import op
import sqlalchemy as sa

revision = "0002_lgpd"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("users", sa.Column("consent_given_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("users", sa.Column("privacy_policy_version", sa.String(20), nullable=True))
    op.add_column("users", sa.Column("anonymized_at", sa.DateTime(timezone=True), nullable=True))

    op.create_table(
        "audit_logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("actor_user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("actor_email", sa.String(255)),
        sa.Column("action", sa.String(80), nullable=False),
        sa.Column("entity", sa.String(80)),
        sa.Column("entity_id", sa.String(80)),
        sa.Column("description", sa.String(500)),
        sa.Column("ip_address", sa.String(64)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_audit_logs_actor_user_id", "audit_logs", ["actor_user_id"])
    op.create_index("ix_audit_logs_action", "audit_logs", ["action"])
    op.create_index("ix_audit_logs_entity", "audit_logs", ["entity"])
    op.create_index("ix_audit_logs_created_at", "audit_logs", ["created_at"])


def downgrade() -> None:
    op.drop_index("ix_audit_logs_created_at", table_name="audit_logs")
    op.drop_index("ix_audit_logs_entity", table_name="audit_logs")
    op.drop_index("ix_audit_logs_action", table_name="audit_logs")
    op.drop_index("ix_audit_logs_actor_user_id", table_name="audit_logs")
    op.drop_table("audit_logs")
    op.drop_column("users", "anonymized_at")
    op.drop_column("users", "privacy_policy_version")
    op.drop_column("users", "consent_given_at")
