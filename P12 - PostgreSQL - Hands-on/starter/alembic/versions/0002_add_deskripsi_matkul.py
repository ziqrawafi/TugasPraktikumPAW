"""add deskripsi column to matkul

Revision ID: 0002_add_deskripsi_matkul
Revises: 0001_initial_matkul
Create Date: 2026-12-09 19:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


revision: str = "0002_add_deskripsi_matkul"
down_revision: Union[str, None] = "0001_initial_matkul"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("matkul", sa.Column("deskripsi", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("matkul", "deskripsi")
