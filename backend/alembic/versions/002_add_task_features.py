"""Add task features: priority, tags, due_date, recurrence

Revision ID: 002
Revises: 001
Create Date: 2025-12-17

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '002'
down_revision: Union[str, None] = '001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add new columns to tasks table
    op.add_column('tasks', sa.Column('priority', sa.Enum('high', 'medium', 'low', name='task_priority'), nullable=True))
    op.add_column('tasks', sa.Column('tags', postgresql.JSON(), nullable=True))
    op.add_column('tasks', sa.Column('due_date', sa.DateTime(timezone=True), nullable=True))
    op.add_column('tasks', sa.Column('recurrence_frequency', sa.Enum('daily', 'weekly', 'monthly', name='recurrence_frequency'), nullable=True))
    op.add_column('tasks', sa.Column('recurrence_interval', sa.Integer(), nullable=False, server_default='1'))
    op.add_column('tasks', sa.Column('recurrence_end_date', sa.DateTime(timezone=True), nullable=True))
    op.add_column('tasks', sa.Column('parent_task_id', postgresql.UUID(as_uuid=True), nullable=True))

    # Add foreign key for recurring task instances
    op.create_foreign_key(
        'fk_tasks_parent_task_id',
        'tasks', 'tasks',
        ['parent_task_id'], ['id'],
        ondelete='CASCADE'
    )

    # Add index for due date queries (improves performance for overdue task queries)
    op.create_index('ix_tasks_due_date', 'tasks', ['due_date'])


def downgrade() -> None:
    # Drop index
    op.drop_index('ix_tasks_due_date', table_name='tasks')

    # Drop foreign key
    op.drop_constraint('fk_tasks_parent_task_id', 'tasks', type_='foreignkey')

    # Drop columns in reverse order
    op.drop_column('tasks', 'parent_task_id')
    op.drop_column('tasks', 'recurrence_end_date')
    op.drop_column('tasks', 'recurrence_interval')
    op.drop_column('tasks', 'recurrence_frequency')
    op.drop_column('tasks', 'due_date')
    op.drop_column('tasks', 'tags')
    op.drop_column('tasks', 'priority')
