"""add phase 4 platform tables

Revision ID: 1f2b3c4d5e6f
Revises: 40b26a61c24b
Create Date: 2026-07-02 18:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "1f2b3c4d5e6f"
down_revision: Union[str, Sequence[str], None] = "40b26a61c24b"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def common_columns():
    return [
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    ]


def upgrade() -> None:
    op.create_table(
        "notifications",
        sa.Column("organization_id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("message", sa.Text(), nullable=True),
        sa.Column("notification_type", sa.String(length=50), nullable=False),
        sa.Column("is_read", sa.Boolean(), nullable=False),
        sa.Column("read_at", sa.DateTime(timezone=True), nullable=True),
        *common_columns(),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"]),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
    )
    op.create_index("ix_notifications_organization_id", "notifications", ["organization_id"])
    op.create_index("ix_notifications_user_id", "notifications", ["user_id"])

    op.create_table(
        "audit_logs",
        sa.Column("organization_id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=True),
        sa.Column("action", sa.String(length=100), nullable=False),
        sa.Column("entity_type", sa.String(length=100), nullable=True),
        sa.Column("entity_id", sa.UUID(), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("metadata_json", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        *common_columns(),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"]),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
    )
    op.create_index("ix_audit_logs_organization_id", "audit_logs", ["organization_id"])
    op.create_index("ix_audit_logs_user_id", "audit_logs", ["user_id"])
    op.create_index("ix_audit_logs_action", "audit_logs", ["action"])

    op.create_table(
        "email_history",
        sa.Column("organization_id", sa.UUID(), nullable=False),
        sa.Column("lead_id", sa.UUID(), nullable=False),
        sa.Column("sent_by", sa.UUID(), nullable=False),
        sa.Column("to_email", sa.String(length=255), nullable=False),
        sa.Column("subject", sa.String(length=500), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("provider", sa.String(length=50), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
        *common_columns(),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"]),
        sa.ForeignKeyConstraint(["lead_id"], ["leads.id"]),
        sa.ForeignKeyConstraint(["sent_by"], ["users.id"]),
    )
    op.create_index("ix_email_history_organization_id", "email_history", ["organization_id"])
    op.create_index("ix_email_history_lead_id", "email_history", ["lead_id"])

    op.create_table(
        "lead_documents",
        sa.Column("organization_id", sa.UUID(), nullable=False),
        sa.Column("lead_id", sa.UUID(), nullable=False),
        sa.Column("uploaded_by", sa.UUID(), nullable=False),
        sa.Column("filename", sa.String(length=255), nullable=False),
        sa.Column("content_type", sa.String(length=100), nullable=True),
        sa.Column("storage_path", sa.String(length=500), nullable=False),
        sa.Column("file_size", sa.Integer(), nullable=False),
        sa.Column("is_deleted", sa.Boolean(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        *common_columns(),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"]),
        sa.ForeignKeyConstraint(["lead_id"], ["leads.id"]),
        sa.ForeignKeyConstraint(["uploaded_by"], ["users.id"]),
    )
    op.create_index("ix_lead_documents_organization_id", "lead_documents", ["organization_id"])
    op.create_index("ix_lead_documents_lead_id", "lead_documents", ["lead_id"])

    op.create_table(
        "integration_connections",
        sa.Column("organization_id", sa.UUID(), nullable=False),
        sa.Column("provider", sa.String(length=50), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column("access_token_encrypted", sa.String(length=1000), nullable=True),
        sa.Column("refresh_token_encrypted", sa.String(length=1000), nullable=True),
        sa.Column("field_mapping", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        *common_columns(),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"]),
    )
    op.create_index("ix_integration_connections_organization_id", "integration_connections", ["organization_id"])
    op.create_index("ix_integration_connections_provider", "integration_connections", ["provider"])

    op.create_table(
        "lead_capture_sources",
        sa.Column("organization_id", sa.UUID(), nullable=False),
        sa.Column("provider", sa.String(length=50), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column("config", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        *common_columns(),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"]),
    )
    op.create_index("ix_lead_capture_sources_organization_id", "lead_capture_sources", ["organization_id"])
    op.create_index("ix_lead_capture_sources_provider", "lead_capture_sources", ["provider"])

    op.create_table(
        "documents",
        sa.Column("organization_id", sa.UUID(), nullable=False),
        sa.Column("uploaded_by", sa.UUID(), nullable=False),
        sa.Column("filename", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column("content_type", sa.String(length=100), nullable=True),
        *common_columns(),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"]),
        sa.ForeignKeyConstraint(["uploaded_by"], ["users.id"]),
    )
    op.create_index("ix_documents_organization_id", "documents", ["organization_id"])

    op.create_table(
        "knowledge_chunks",
        sa.Column("organization_id", sa.UUID(), nullable=False),
        sa.Column("document_id", sa.UUID(), nullable=False),
        sa.Column("chunk_index", sa.Integer(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("embedding_placeholder", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        *common_columns(),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"]),
        sa.ForeignKeyConstraint(["document_id"], ["documents.id"]),
    )
    op.create_index("ix_knowledge_chunks_organization_id", "knowledge_chunks", ["organization_id"])
    op.create_index("ix_knowledge_chunks_document_id", "knowledge_chunks", ["document_id"])

    op.create_table(
        "widget_conversations",
        sa.Column("organization_id", sa.UUID(), nullable=False),
        sa.Column("visitor_id", sa.String(length=255), nullable=False),
        sa.Column("visitor_email", sa.String(length=255), nullable=True),
        sa.Column("visitor_name", sa.String(length=255), nullable=True),
        sa.Column("status", sa.String(length=50), nullable=False),
        *common_columns(),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"]),
    )
    op.create_index("ix_widget_conversations_organization_id", "widget_conversations", ["organization_id"])
    op.create_index("ix_widget_conversations_visitor_id", "widget_conversations", ["visitor_id"])

    op.create_table(
        "widget_messages",
        sa.Column("conversation_id", sa.UUID(), nullable=False),
        sa.Column("sender", sa.String(length=50), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        *common_columns(),
        sa.ForeignKeyConstraint(["conversation_id"], ["widget_conversations.id"]),
    )
    op.create_index("ix_widget_messages_conversation_id", "widget_messages", ["conversation_id"])

    op.create_table(
        "widget_events",
        sa.Column("conversation_id", sa.UUID(), nullable=False),
        sa.Column("event_type", sa.String(length=100), nullable=False),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        *common_columns(),
        sa.ForeignKeyConstraint(["conversation_id"], ["widget_conversations.id"]),
    )
    op.create_index("ix_widget_events_conversation_id", "widget_events", ["conversation_id"])


def downgrade() -> None:
    for table, indexes in [
        ("widget_events", ["ix_widget_events_conversation_id"]),
        ("widget_messages", ["ix_widget_messages_conversation_id"]),
        ("widget_conversations", ["ix_widget_conversations_organization_id", "ix_widget_conversations_visitor_id"]),
        ("knowledge_chunks", ["ix_knowledge_chunks_organization_id", "ix_knowledge_chunks_document_id"]),
        ("documents", ["ix_documents_organization_id"]),
        ("lead_capture_sources", ["ix_lead_capture_sources_organization_id", "ix_lead_capture_sources_provider"]),
        ("integration_connections", ["ix_integration_connections_organization_id", "ix_integration_connections_provider"]),
        ("lead_documents", ["ix_lead_documents_organization_id", "ix_lead_documents_lead_id"]),
        ("email_history", ["ix_email_history_organization_id", "ix_email_history_lead_id"]),
        ("audit_logs", ["ix_audit_logs_organization_id", "ix_audit_logs_user_id", "ix_audit_logs_action"]),
        ("notifications", ["ix_notifications_organization_id", "ix_notifications_user_id"]),
    ]:
        for index in indexes:
            op.drop_index(index, table_name=table)
        op.drop_table(table)
