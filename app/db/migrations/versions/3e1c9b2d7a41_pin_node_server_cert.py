"""pin node server certificate

Revision ID: 3e1c9b2d7a41
Revises: 12b7605945aa
Create Date: 2026-11-28 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '3e1c9b2d7a41'
down_revision = '12b7605945aa'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column('nodes', sa.Column('server_cert', sa.Text(), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table('nodes') as batch_op:
        batch_op.drop_column('server_cert')
