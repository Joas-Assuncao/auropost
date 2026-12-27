"""approval workflow: content_approvers, approval_events, external_approval_links

Revision ID: 0008
Revises: 0007
Create Date: 2026-05-09

Adiciona as tabelas necessárias para o workflow de aprovação interno
e o portal externo de aprovação para clientes:

- content_approvers: designação de aprovadores por publication
- approval_events: auditoria de ações de aprovação
- external_approval_links: magic links para aprovação sem conta
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0008"
down_revision: str | None = "0007"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "content_approvers",
        sa.Column("id", sa.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "publication_id",
            sa.UUID(as_uuid=True),
            sa.ForeignKey("content_publications.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "user_id",
            sa.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("position", sa.Integer, nullable=False, server_default="0"),
        sa.Column(
            "assigned_by",
            sa.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "assigned_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_index(
        "ix_content_approvers_publication_user",
        "content_approvers",
        ["publication_id", "user_id"],
        unique=True,
    )
    op.create_index(
        "ix_content_approvers_publication_position",
        "content_approvers",
        ["publication_id", "position"],
    )

    op.create_table(
        "approval_events",
        sa.Column("id", sa.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "publication_id",
            sa.UUID(as_uuid=True),
            sa.ForeignKey("content_publications.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("actor_type", sa.String(50), nullable=False),
        sa.Column(
            "actor_user_id",
            sa.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("actor_external_email", sa.String, nullable=True),
        sa.Column("actor_external_name", sa.String, nullable=True),
        sa.Column("event_type", sa.String(50), nullable=False),
        sa.Column("note", sa.Text, nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_index(
        "ix_approval_events_publication_id",
        "approval_events",
        ["publication_id"],
    )

    op.create_table(
        "external_approval_links",
        sa.Column("id", sa.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "publication_id",
            sa.UUID(as_uuid=True),
            sa.ForeignKey("content_publications.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("token_hash", sa.String(64), nullable=False, unique=True),
        sa.Column(
            "created_by",
            sa.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("client_email", sa.String, nullable=True),
        sa.Column("client_name", sa.String, nullable=True),
        sa.Column("last_accessed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_index(
        "ix_external_approval_links_token_hash",
        "external_approval_links",
        ["token_hash"],
        unique=True,
    )
    op.create_index(
        "ix_external_approval_links_publication_id",
        "external_approval_links",
        ["publication_id"],
    )


def downgrade() -> None:
    op.drop_table("external_approval_links")
    op.drop_table("approval_events")
    op.drop_table("content_approvers")
