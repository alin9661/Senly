"""add data sources, ingestion jobs, and document source tracking

Revision ID: a1b2c3d4e5f6
Revises: 29223f557cc2
Create Date: 2026-01-31 16:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'a1b2c3d4e5f6'
down_revision: Union[str, None] = '29223f557cc2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create source_type enum
    source_type_enum = postgresql.ENUM(
        'sec_edgar', 'massive_news', 'massive_market', 'company_data',
        name='source_type', create_type=True,
    )
    source_type_enum.create(op.get_bind(), checkfirst=True)

    # Create job_status enum
    job_status_enum = postgresql.ENUM(
        'pending', 'running', 'completed', 'failed',
        name='job_status', create_type=True,
    )
    job_status_enum.create(op.get_bind(), checkfirst=True)

    # Create data_source_configs table
    op.create_table(
        'data_source_configs',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('source_type', source_type_enum, nullable=False),
        sa.Column('name', sa.String(200), nullable=False),
        sa.Column('enabled', sa.Boolean(), server_default='true'),
        sa.Column('schedule_cron', sa.String(100), nullable=True),
        sa.Column('config', postgresql.JSONB(), server_default='{}'),
        sa.Column('last_run_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
    )

    # Create ingestion_jobs table
    op.create_table(
        'ingestion_jobs',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('source_config_id', sa.UUID(), nullable=True),
        sa.Column('source_type', source_type_enum, nullable=False),
        sa.Column('status', job_status_enum, server_default='pending'),
        sa.Column('trigger', sa.String(50), server_default="'manual'"),
        sa.Column('items_fetched', sa.Integer(), server_default='0'),
        sa.Column('items_ingested', sa.Integer(), server_default='0'),
        sa.Column('items_skipped', sa.Integer(), server_default='0'),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('params', postgresql.JSONB(), server_default='{}'),
        sa.Column('started_at', sa.DateTime(), server_default=sa.func.now()),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
    )

    # Add source_type and external_id columns to documents
    op.add_column('documents', sa.Column('source_type', sa.String(50), nullable=True))
    op.add_column('documents', sa.Column('external_id', sa.String(500), nullable=True))
    op.create_unique_constraint('uq_documents_external_id', 'documents', ['external_id'])

    # Add new entity_type enum values
    op.execute("ALTER TYPE entity_type ADD VALUE IF NOT EXISTS 'filing'")
    op.execute("ALTER TYPE entity_type ADD VALUE IF NOT EXISTS 'financial_metric'")

    # Add new relationship_type enum values
    op.execute("ALTER TYPE relationship_type ADD VALUE IF NOT EXISTS 'filed_by'")
    op.execute("ALTER TYPE relationship_type ADD VALUE IF NOT EXISTS 'reported_in'")
    op.execute("ALTER TYPE relationship_type ADD VALUE IF NOT EXISTS 'officer_of'")


def downgrade() -> None:
    op.drop_constraint('uq_documents_external_id', 'documents', type_='unique')
    op.drop_column('documents', 'external_id')
    op.drop_column('documents', 'source_type')

    op.drop_table('ingestion_jobs')
    op.drop_table('data_source_configs')

    # Note: PostgreSQL does not support removing enum values.
    # The source_type and job_status enums will persist.
    op.execute("DROP TYPE IF EXISTS job_status")
    op.execute("DROP TYPE IF EXISTS source_type")
