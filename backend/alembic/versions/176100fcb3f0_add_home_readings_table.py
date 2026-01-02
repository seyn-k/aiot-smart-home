"""Add home_readings table

Revision ID: 176100fcb3f0
Revises: 001_initial
Create Date: 2025-12-30 05:26:08.452435

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '176100fcb3f0'
down_revision: Union[str, None] = '001_initial'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create home_readings table for storing imported dataset
    op.create_table('home_readings',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('home_id', sa.UUID(), nullable=True),
        sa.Column('use_kw', sa.Float(), nullable=False, server_default='0'),
        sa.Column('gen_kw', sa.Float(), nullable=False, server_default='0'),
        sa.Column('house_overall_kw', sa.Float(), nullable=False, server_default='0'),
        sa.Column('solar_kw', sa.Float(), nullable=False, server_default='0'),
        sa.Column('dishwasher_kw', sa.Float(), nullable=True),
        sa.Column('furnace_1_kw', sa.Float(), nullable=True),
        sa.Column('furnace_2_kw', sa.Float(), nullable=True),
        sa.Column('home_office_kw', sa.Float(), nullable=True),
        sa.Column('fridge_kw', sa.Float(), nullable=True),
        sa.Column('wine_cellar_kw', sa.Float(), nullable=True),
        sa.Column('garage_door_kw', sa.Float(), nullable=True),
        sa.Column('kitchen_12_kw', sa.Float(), nullable=True),
        sa.Column('kitchen_14_kw', sa.Float(), nullable=True),
        sa.Column('kitchen_38_kw', sa.Float(), nullable=True),
        sa.Column('barn_kw', sa.Float(), nullable=True),
        sa.Column('well_kw', sa.Float(), nullable=True),
        sa.Column('microwave_kw', sa.Float(), nullable=True),
        sa.Column('living_room_kw', sa.Float(), nullable=True),
        sa.Column('temperature', sa.Float(), nullable=True),
        sa.Column('apparent_temperature', sa.Float(), nullable=True),
        sa.Column('humidity', sa.Float(), nullable=True),
        sa.Column('visibility', sa.Float(), nullable=True),
        sa.Column('pressure', sa.Float(), nullable=True),
        sa.Column('wind_speed', sa.Float(), nullable=True),
        sa.Column('wind_bearing', sa.Integer(), nullable=True),
        sa.Column('cloud_cover', sa.Float(), nullable=True),
        sa.Column('precip_intensity', sa.Float(), nullable=True),
        sa.Column('precip_probability', sa.Float(), nullable=True),
        sa.Column('dew_point', sa.Float(), nullable=True),
        sa.Column('weather_summary', sa.String(length=100), nullable=True),
        sa.Column('weather_icon', sa.String(length=50), nullable=True),
        sa.ForeignKeyConstraint(['home_id'], ['homes.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_home_readings_home_time', 'home_readings', ['home_id', 'time'], unique=False)
    op.create_index('idx_home_readings_time', 'home_readings', ['time'], unique=False)


def downgrade() -> None:
    op.drop_index('idx_home_readings_time', table_name='home_readings')
    op.drop_index('idx_home_readings_home_time', table_name='home_readings')
    op.drop_table('home_readings')
