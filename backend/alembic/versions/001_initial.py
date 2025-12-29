"""Initial migration with all models

Revision ID: 001_initial
Revises: 
Create Date: 2024-12-29

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('email', sa.String(255), unique=True, nullable=False, index=True),
        sa.Column('password_hash', sa.String(255), nullable=False),
        sa.Column('full_name', sa.String(100)),
        sa.Column('phone', sa.String(20)),
        sa.Column('timezone', sa.String(50), default='UTC'),
        sa.Column('notification_preferences', postgresql.JSON, default={}),
        sa.Column('is_active', sa.Boolean, default=True),
        sa.Column('is_verified', sa.Boolean, default=False),
        sa.Column('created_at', sa.DateTime(timezone=True), default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), default=sa.func.now(), onupdate=sa.func.now()),
    )

    # Create homes table
    op.create_table(
        'homes',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('address', sa.Text),
        sa.Column('latitude', sa.Float),
        sa.Column('longitude', sa.Float),
        sa.Column('timezone', sa.String(50)),
        sa.Column('settings', postgresql.JSON, default={}),
        sa.Column('created_at', sa.DateTime(timezone=True), default=sa.func.now()),
    )

    # Create home_memberships table
    op.create_table(
        'home_memberships',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('home_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('homes.id', ondelete='CASCADE'), nullable=False),
        sa.Column('role', sa.String(20), default='member'),
        sa.Column('invited_at', sa.DateTime(timezone=True), default=sa.func.now()),
        sa.Column('accepted_at', sa.DateTime(timezone=True)),
    )

    # Create user_sessions table
    op.create_table(
        'user_sessions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('token_hash', sa.String(255), nullable=False),
        sa.Column('device_info', postgresql.JSON),
        sa.Column('ip_address', sa.String(45)),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), default=sa.func.now()),
    )

    # Create rooms table
    op.create_table(
        'rooms',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('home_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('homes.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('slug', sa.String(100), nullable=False, index=True),
        sa.Column('room_type', sa.String(50), default='other'),
        sa.Column('icon', sa.String(50)),
        sa.Column('floor', sa.Integer, default=0),
        sa.Column('created_at', sa.DateTime(timezone=True), default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), default=sa.func.now(), onupdate=sa.func.now()),
    )

    # Create devices table
    op.create_table(
        'devices',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('home_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('homes.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('device_type', sa.String(30), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('manufacturer', sa.String(100)),
        sa.Column('model', sa.String(100)),
        sa.Column('firmware_version', sa.String(50)),
        sa.Column('mac_address', sa.String(17), unique=True, index=True),
        sa.Column('mqtt_topic', sa.String(255), unique=True, nullable=False, index=True),
        sa.Column('status', sa.String(20), default='offline'),
        sa.Column('is_on', sa.Boolean, default=False),
        sa.Column('power_rating_watts', sa.Integer),
        sa.Column('room', sa.String(50)),
        sa.Column('device_metadata', postgresql.JSON, default={}),
        sa.Column('last_seen_at', sa.DateTime(timezone=True)),
        sa.Column('created_at', sa.DateTime(timezone=True), default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), default=sa.func.now(), onupdate=sa.func.now()),
    )

    # Create device_credentials table
    op.create_table(
        'device_credentials',
        sa.Column('device_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('devices.id', ondelete='CASCADE'), primary_key=True),
        sa.Column('client_id', sa.String(255), unique=True, nullable=False),
        sa.Column('secret_hash', sa.String(255), nullable=False),
        sa.Column('certificate', sa.Text),
        sa.Column('created_at', sa.DateTime(timezone=True), default=sa.func.now()),
        sa.Column('last_used_at', sa.DateTime(timezone=True)),
    )

    # Create scenes table
    op.create_table(
        'scenes',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('home_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('homes.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('created_by', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='SET NULL')),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('description', sa.String(500)),
        sa.Column('icon', sa.String(50)),
        sa.Column('actions', postgresql.JSON, default=[]),
        sa.Column('is_favorite', sa.Boolean, default=False),
        sa.Column('last_activated_at', sa.DateTime(timezone=True)),
        sa.Column('created_at', sa.DateTime(timezone=True), default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), default=sa.func.now(), onupdate=sa.func.now()),
    )

    # Create automation_rules table
    op.create_table(
        'automation_rules',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('home_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('homes.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('description', sa.Text),
        sa.Column('trigger_type', sa.String(30), nullable=False),
        sa.Column('trigger_config', postgresql.JSON, default={}),
        sa.Column('action_type', sa.String(30), nullable=False),
        sa.Column('action_config', postgresql.JSON, default={}),
        sa.Column('target_device_ids', postgresql.ARRAY(sa.String), default=[]),
        sa.Column('is_enabled', sa.Boolean, default=True),
        sa.Column('priority', sa.Integer, default=0),
        sa.Column('last_triggered_at', sa.DateTime(timezone=True)),
        sa.Column('trigger_count', sa.Integer, default=0),
        sa.Column('created_at', sa.DateTime(timezone=True), default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), default=sa.func.now(), onupdate=sa.func.now()),
    )

    # Create automation_logs table
    op.create_table(
        'automation_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('rule_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('automation_rules.id', ondelete='CASCADE'), nullable=False),
        sa.Column('triggered_at', sa.DateTime(timezone=True), default=sa.func.now()),
        sa.Column('status', sa.String(20), nullable=False),
        sa.Column('trigger_reason', sa.Text),
        sa.Column('actions_executed', postgresql.JSON, default=[]),
        sa.Column('error_message', sa.Text),
        sa.Column('execution_time_ms', sa.Integer),
    )

    # Create activity_logs table
    op.create_table(
        'activity_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('home_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('homes.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('log_type', sa.String(20), default='info'),
        sa.Column('category', sa.String(30), default='system'),
        sa.Column('message', sa.Text, nullable=False),
        sa.Column('details', postgresql.JSON, default={}),
        sa.Column('device_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('devices.id', ondelete='SET NULL')),
        sa.Column('automation_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('automation_rules.id', ondelete='SET NULL')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='SET NULL')),
        sa.Column('is_read', sa.Boolean, default=False),
        sa.Column('created_at', sa.DateTime(timezone=True), default=sa.func.now(), index=True),
    )

    # Create energy_logs table (time-series data)
    op.create_table(
        'energy_logs',
        sa.Column('time', sa.DateTime(timezone=True), nullable=False, index=True),
        sa.Column('device_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('devices.id', ondelete='CASCADE'), nullable=False),
        sa.Column('power_watts', sa.Float, nullable=False),
        sa.Column('voltage', sa.Float),
        sa.Column('current_amps', sa.Float),
        sa.Column('energy_kwh', sa.Float),
        sa.Column('power_factor', sa.Float),
        sa.Column('is_on', sa.Boolean, nullable=False),
        sa.PrimaryKeyConstraint('time', 'device_id'),
    )

    # Create AI models table
    op.create_table(
        'ai_models',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('home_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('homes.id', ondelete='CASCADE'), nullable=False),
        sa.Column('model_type', sa.String(50), nullable=False),
        sa.Column('version', sa.String(20)),
        sa.Column('model_path', sa.String(500)),
        sa.Column('metrics', postgresql.JSON, default={}),
        sa.Column('is_active', sa.Boolean, default=True),
        sa.Column('trained_at', sa.DateTime(timezone=True)),
        sa.Column('created_at', sa.DateTime(timezone=True), default=sa.func.now()),
    )

    # Create AI predictions table
    op.create_table(
        'ai_predictions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('model_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('ai_models.id', ondelete='CASCADE')),
        sa.Column('device_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('devices.id', ondelete='CASCADE')),
        sa.Column('prediction_type', sa.String(50), nullable=False),
        sa.Column('predicted_action', sa.String(50)),
        sa.Column('predicted_value', postgresql.JSON),
        sa.Column('confidence', sa.Float),
        sa.Column('reasoning', sa.Text),
        sa.Column('status', sa.String(20), default='pending'),
        sa.Column('user_feedback', sa.String(20)),
        sa.Column('predicted_for', sa.DateTime(timezone=True)),
        sa.Column('created_at', sa.DateTime(timezone=True), default=sa.func.now()),
        sa.Column('executed_at', sa.DateTime(timezone=True)),
    )

    # Create usage_patterns table
    op.create_table(
        'usage_patterns',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('device_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('devices.id', ondelete='CASCADE'), nullable=False),
        sa.Column('day_of_week', sa.Integer, nullable=False),
        sa.Column('hour_of_day', sa.Integer, nullable=False),
        sa.Column('avg_power', sa.Float),
        sa.Column('on_probability', sa.Float),
        sa.Column('sample_count', sa.Integer, default=0),
        sa.Column('updated_at', sa.DateTime(timezone=True), default=sa.func.now()),
    )

    # Create indexes for time-series queries
    op.create_index('ix_energy_logs_device_time', 'energy_logs', ['device_id', 'time'])
    op.create_index('ix_activity_logs_home_time', 'activity_logs', ['home_id', 'created_at'])


def downgrade() -> None:
    # Drop tables in reverse order
    op.drop_table('usage_patterns')
    op.drop_table('ai_predictions')
    op.drop_table('ai_models')
    op.drop_table('energy_logs')
    op.drop_table('activity_logs')
    op.drop_table('automation_logs')
    op.drop_table('automation_rules')
    op.drop_table('scenes')
    op.drop_table('device_credentials')
    op.drop_table('devices')
    op.drop_table('rooms')
    op.drop_table('user_sessions')
    op.drop_table('home_memberships')
    op.drop_table('homes')
    op.drop_table('users')
