"""Initial schema with UUID extension

Revision ID: 001
Revises:
Create Date: 2025-12-13

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Enable UUID extension
    op.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"')

    # Create ENUM types
    op.execute("CREATE TYPE task_status AS ENUM ('pending', 'completed')")
    op.execute("CREATE TYPE task_priority AS ENUM ('high', 'medium', 'low')")
    op.execute("CREATE TYPE user_language AS ENUM ('en', 'ur')")
    op.execute("CREATE TYPE recurrence_frequency AS ENUM ('daily', 'weekly', 'monthly')")
    op.execute("CREATE TYPE reminder_status AS ENUM ('pending', 'sent', 'failed')")


def downgrade() -> None:
    # Drop ENUM types
    op.execute("DROP TYPE IF EXISTS reminder_status")
    op.execute("DROP TYPE IF EXISTS recurrence_frequency")
    op.execute("DROP TYPE IF EXISTS user_language")
    op.execute("DROP TYPE IF EXISTS task_priority")
    op.execute("DROP TYPE IF EXISTS task_status")

    # Drop UUID extension
    op.execute('DROP EXTENSION IF EXISTS "uuid-ossp"')
