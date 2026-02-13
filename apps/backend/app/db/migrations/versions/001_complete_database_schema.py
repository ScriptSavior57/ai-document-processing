"""Complete database schema with all features - Combined Migration

Revision ID: 001_complete_database_schema
Revises:
Create Date: 2025-10-06

This migration creates the complete database schema including all features
from migrations 001-006 combined into a single file:

- All core tables (users, jobs, folders, buildings, etc.)
- All relation tables with points_pt feature
- Notifications table (without user_id, with actual_url, without auto_dismiss)
- Job parameter fields (jvm_client_code, client_name, job_code) - no pjc field
- table_figures table (renamed from figures)
- equipments table (renamed from elements)
- equipment references (drawing_equipment_relation, equipment_id columns)
- All indexes and constraints
- All enum fields stored as String types in database

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import mysql

# revision identifiers, used by Alembic.
revision: str = "001_complete_database_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Note: Models use Enum types but database stores them as String

    # Create folders table
    op.create_table(
        "folders",
        sa.Column("id", mysql.CHAR(36), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
        sa.Column("deleted_at", sa.DateTime, nullable=True),
    )

    # Create users table
    op.create_table(
        "users",
        sa.Column("id", mysql.CHAR(36), primary_key=True),
        sa.Column("first_name", sa.String(255), nullable=False),
        sa.Column("last_name", sa.String(255), nullable=False),
        sa.Column("email_address", sa.String(255), nullable=False, unique=True, index=True),
        sa.Column("password", sa.String(255), nullable=False),
        sa.Column("role", sa.String(50), nullable=False),  # Enum stored as String
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
        sa.Column("deleted_at", sa.DateTime, nullable=True),
    )

    # Create buildings table
    op.create_table(
        "buildings",
        sa.Column("id", mysql.CHAR(36), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
        sa.Column("deleted_at", sa.DateTime, nullable=True),
    )

    # Create jobs table (without pjc field - removed in migration 002)
    op.create_table(
        "jobs",
        sa.Column("id", mysql.CHAR(36), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("jvm_client_code", sa.String(100), nullable=False),
        sa.Column("client_name", sa.String(100), nullable=False),
        sa.Column("job_code", sa.String(100), nullable=False, unique=True, index=True),
        sa.Column("summary", sa.String(255), nullable=True),
        sa.Column("description", sa.String(255), nullable=True),
        sa.Column("status", sa.String(50), nullable=False, default='NEW'),  # Enum stored as String
        sa.Column("year_built", sa.String(255), nullable=True),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
        sa.Column("deleted_at", sa.DateTime, nullable=True),
    )

    # Create job_user_relation table
    op.create_table(
        "job_user_relation",
        sa.Column("id", mysql.CHAR(36), primary_key=True),
        sa.Column("user_id", mysql.CHAR(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),  # Match model: ondelete="CASCADE"
        sa.Column("job_id", mysql.CHAR(36), sa.ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False),  # Match model: ondelete="CASCADE"
        sa.Column("type", sa.String(50), nullable=False, default='STAFF'),  # Enum stored as String
        sa.UniqueConstraint("job_id", "user_id", name="uq_job_user"),
    )

    # Create building_job_relation table
    op.create_table(
        "building_job_relation",
        sa.Column("id", mysql.CHAR(36), primary_key=True),
        sa.Column("building_id", mysql.CHAR(36), sa.ForeignKey("buildings.id", ondelete="CASCADE"), nullable=False),  # Match model: ondelete="CASCADE"
        sa.Column("job_id", mysql.CHAR(36), sa.ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False),  # Match model: ondelete="CASCADE"
        sa.UniqueConstraint("building_id", "job_id", name="uq_building_job"),
    )

    # Create files table
    op.create_table(
        "files",
        sa.Column("id", mysql.CHAR(36), primary_key=True),
        sa.Column("file_name", sa.String(255), nullable=False),
        sa.Column("file_path", sa.String(255), nullable=False),  # Match model: String(255), nullable=False
        sa.Column("content_type", sa.String(100), nullable=True),  # Match model: nullable=True
        sa.Column("type", sa.String(100), nullable=True),  # Match model: String(100), nullable=True (not Enum)
        sa.Column("building_id", mysql.CHAR(36), sa.ForeignKey("buildings.id"), nullable=True),  # Match model: nullable=True
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
        sa.Column("deleted_at", sa.DateTime, nullable=True),
    )

    # Create generations table
    op.create_table(
        "generations",
        sa.Column("id", mysql.CHAR(36), primary_key=True),
        sa.Column("job_id", mysql.CHAR(36), sa.ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False),  # Match model: ondelete="CASCADE"
        sa.Column("launched_at", sa.DateTime, nullable=True),
        sa.Column("batch_1_status", sa.String(50), nullable=False, default='NOT_TRIGGERED'),  # Match model: nullable=False with default
        sa.Column("batch_1_updated_at", sa.DateTime, nullable=True),
        sa.Column("batch_2_status", sa.String(50), nullable=False, default='NOT_TRIGGERED'),  # Match model: nullable=False with default
        sa.Column("batch_2_updated_at", sa.DateTime, nullable=True),
        sa.Column("batch_3_status", sa.String(50), nullable=False, default='NOT_TRIGGERED'),  # Match model: nullable=False with default
        sa.Column("batch_3_updated_at", sa.DateTime, nullable=True),
        sa.Column("batch_4_status", sa.String(50), nullable=False, default='NOT_TRIGGERED'),  # Match model: nullable=False with default
        sa.Column("batch_4_updated_at", sa.DateTime, nullable=True),
        sa.Column("batch_5_status", sa.String(50), nullable=False, default='NOT_TRIGGERED'),  # Match model: nullable=False with default
        sa.Column("batch_5_updated_at", sa.DateTime, nullable=True),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
        sa.Column("deleted_at", sa.DateTime, nullable=True),
    )

    # Note: Model uses 'drawings' table, not 'diagrams'. The drawings table is created below.

    # Create floors table
    op.create_table(
        "floors",
        sa.Column("id", mysql.CHAR(36), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("job_id", mysql.CHAR(36), sa.ForeignKey("jobs.id"), nullable=True),
        sa.Column("uploaded_drawing_type", sa.String(50), nullable=True),  # Enum stored as String (matches model)
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
        sa.Column("deleted_at", sa.DateTime, nullable=True),
    )

    # Create rooms table
    op.create_table(
        "rooms",
        sa.Column("id", mysql.CHAR(36), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("uploaded_drawing_type", sa.String(50), nullable=True),  # Enum stored as String (matches model)
        sa.Column("file_id", mysql.CHAR(36), sa.ForeignKey("files.id"), nullable=True),
        sa.Column("job_id", mysql.CHAR(36), sa.ForeignKey("jobs.id"), nullable=True),
        sa.Column("generation_id", mysql.CHAR(36), sa.ForeignKey("generations.id"), nullable=True),
        sa.Column("floor_id", mysql.CHAR(36), sa.ForeignKey("floors.id"), nullable=True),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
        sa.Column("deleted_at", sa.DateTime, nullable=True),
    )

    # Create table_figures table (renamed from figures in migration 005)
    op.create_table(
        "table_figures",
        sa.Column("id", mysql.CHAR(36), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("extracted_type", sa.String(100), nullable=True),
        sa.Column("uploaded_drawing_type", sa.String(50), nullable=True),  # Enum stored as String (matches model)
        sa.Column("columns", sa.JSON, nullable=True),
        sa.Column("column_with_code", sa.String(100), nullable=True),
        sa.Column("records", sa.JSON, nullable=True),
        sa.Column("job_id", mysql.CHAR(36), sa.ForeignKey("jobs.id"), nullable=True),
        sa.Column("generation_id", mysql.CHAR(36), sa.ForeignKey("generations.id"), nullable=True),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
        sa.Column("deleted_at", sa.DateTime, nullable=True),
    )

    # Create equipments table (renamed from elements in migration 006)
    op.create_table(
        "equipments",
        sa.Column("id", mysql.CHAR(36), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("code", sa.String(100), nullable=True),
        sa.Column("extracted_type", sa.String(100), nullable=True),
        sa.Column("uploaded_drawing_type", sa.String(50), nullable=True),  # Enum stored as String (matches model)
        sa.Column("status", sa.String(50), nullable=True, default='Available'),  # Enum stored as String
        sa.Column("file_id", mysql.CHAR(36), sa.ForeignKey("files.id"), nullable=True),
        sa.Column("job_id", mysql.CHAR(36), sa.ForeignKey("jobs.id"), nullable=True),
        sa.Column("generation_id", mysql.CHAR(36), sa.ForeignKey("generations.id"), nullable=True),
        sa.Column("table_figure_id", mysql.CHAR(36), sa.ForeignKey("table_figures.id"), nullable=True),  # Renamed from figure_id in migration 005
        sa.Column("room_id", mysql.CHAR(36), sa.ForeignKey("rooms.id"), nullable=True),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
        sa.Column("deleted_at", sa.DateTime, nullable=True),
    )

    # Create drawings table (matches Drawing model)
    op.create_table(
        "drawings",
        sa.Column("id", mysql.CHAR(36), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("file", sa.String(255), nullable=True),  # File name (e.g., "F002.pdf")
        sa.Column("uploaded_file_id", mysql.CHAR(36), sa.ForeignKey("files.id"), nullable=True),  # Foreign key to files table
        sa.Column("page", sa.Integer, nullable=True),  # Page number in the PDF file
        sa.Column("extracted_type", sa.String(100), nullable=True),  # Type extracted from processing (e.g., "Architecture")
        sa.Column("uploaded_drawing_type", sa.String(50), nullable=True),  # Enum stored as String
        sa.Column("job_id", mysql.CHAR(36), sa.ForeignKey("jobs.id"), nullable=True),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
        sa.Column("deleted_at", sa.DateTime, nullable=True),
    )

    # Create notifications table (updated structure from migration 003)
    # - No user_id column
    # - generation_id and job_id are required (not nullable)
    # - actual_url instead of action_url
    # - No auto_dismiss column
    op.create_table(
        "notifications",
        sa.Column("id", mysql.CHAR(36), primary_key=True),
        sa.Column("job_id", mysql.CHAR(36), sa.ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False),  # Match model: ondelete="CASCADE"
        sa.Column("generation_id", mysql.CHAR(36), sa.ForeignKey("generations.id", ondelete="CASCADE"), nullable=False),  # Match model: ondelete="CASCADE"
        sa.Column("type", sa.String(50), nullable=False),  # Enum stored as String
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("status", sa.String(50), nullable=False, default='UNREAD'),  # Enum stored as String
        sa.Column("batch_number", sa.String(10), nullable=True),
        sa.Column("error_details", sa.Text(), nullable=True),
        sa.Column("actual_url", sa.String(500), nullable=True),  # Renamed from action_url (migration 003)
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
        sa.Column("read_at", sa.DateTime, nullable=True),
        sa.Column("deleted_at", sa.DateTime, nullable=True),
    )

    # Create relation tables with points_pt feature (replaced bbox_pt/bbox_relative in migration 004)
    # drawing_equipment_relation (renamed from drawing_element_relation in migration 006)
    op.create_table(
        "drawing_equipment_relation",
        sa.Column("id", mysql.CHAR(36), primary_key=True),
        sa.Column("drawing_id", mysql.CHAR(36), sa.ForeignKey("drawings.id"), nullable=False),
        sa.Column("equipment_id", mysql.CHAR(36), sa.ForeignKey("equipments.id"), nullable=False),  # Renamed from element_id (migration 006)
        sa.Column("background_image_size", sa.JSON, nullable=True),
        sa.Column("background_image_path", mysql.CHAR(255), nullable=True),
        sa.Column("points_pt", sa.JSON, nullable=True, comment='Points in pixel coordinates as a 1-dimensional number array: [x1, y1, x2, y2, x3, y3, ...]'),  # Replaced bbox_pt/bbox_relative (migration 004)
        sa.UniqueConstraint("drawing_id", "equipment_id", name="uq_drawing_equipment"),
    )

    op.create_table(
        "drawing_figure_relation",
        sa.Column("id", mysql.CHAR(36), primary_key=True),
        sa.Column("drawing_id", mysql.CHAR(36), sa.ForeignKey("drawings.id"), nullable=False),
        sa.Column("table_figure_id", mysql.CHAR(36), sa.ForeignKey("table_figures.id"), nullable=False),  # Renamed from figure_id (migration 005)
        sa.Column("background_image_size", sa.JSON, nullable=True),
        sa.Column("background_image_path", mysql.CHAR(255), nullable=True),
        sa.Column("points_pt", sa.JSON, nullable=True, comment='Points in pixel coordinates as a 1-dimensional number array: [x1, y1, x2, y2, x3, y3, ...]'),  # Replaced bbox_pt/bbox_relative (migration 004)
        sa.UniqueConstraint("drawing_id", "table_figure_id", name="uq_drawing_figure"),  # Match model name
    )

    op.create_table(
        "drawing_floor_relation",
        sa.Column("id", mysql.CHAR(36), primary_key=True),
        sa.Column("drawing_id", mysql.CHAR(36), sa.ForeignKey("drawings.id"), nullable=False),
        sa.Column("floor_id", mysql.CHAR(36), sa.ForeignKey("floors.id"), nullable=False),
        sa.Column("background_image_size", sa.JSON, nullable=True),
        sa.Column("background_image_path", mysql.CHAR(255), nullable=True),
        sa.Column("points_pt", sa.JSON, nullable=True, comment='Points in pixel coordinates as a 1-dimensional number array: [x1, y1, x2, y2, x3, y3, ...]'),  # Replaced bbox_pt/bbox_relative (migration 004)
        sa.UniqueConstraint("drawing_id", "floor_id", name="uq_drawing_floor"),
    )

    op.create_table(
        "drawing_room_relation",
        sa.Column("id", mysql.CHAR(36), primary_key=True),
        sa.Column("drawing_id", mysql.CHAR(36), sa.ForeignKey("drawings.id"), nullable=False),
        sa.Column("room_id", mysql.CHAR(36), sa.ForeignKey("rooms.id"), nullable=False),
        sa.Column("background_image_size", sa.JSON, nullable=True),
        sa.Column("background_image_path", mysql.CHAR(255), nullable=True),
        sa.Column("points_pt", sa.JSON, nullable=True, comment='Points in pixel coordinates as a 1-dimensional number array: [x1, y1, x2, y2, x3, y3, ...]'),  # Replaced bbox_pt/bbox_relative (migration 004)
        sa.UniqueConstraint("drawing_id", "room_id", name="uq_drawing_room"),
    )

    op.create_table(
        "equipment_figure_relation",
        sa.Column("id", mysql.CHAR(36), primary_key=True),
        sa.Column("equipment_id", mysql.CHAR(36), sa.ForeignKey("equipments.id"), nullable=False),  # Renamed from element_id (migration 006)
        sa.Column("table_figure_id", mysql.CHAR(36), sa.ForeignKey("table_figures.id"), nullable=False),  # Renamed from figure_id (migration 005)
        sa.Column("background_image_size", sa.JSON, nullable=True),
        sa.Column("background_image_path", mysql.CHAR(255), nullable=True),
        sa.Column("points_pt", sa.JSON, nullable=True, comment='Points in pixel coordinates as a 1-dimensional number array: [x1, y1, x2, y2, x3, y3, ...]'),  # Replaced bbox_pt/bbox_relative (migration 004)
        sa.UniqueConstraint("equipment_id", "table_figure_id", name="uq_equipment_figure"),  # Match model name
    )

    op.create_table(
        "equipment_room_relation",
        sa.Column("id", mysql.CHAR(36), primary_key=True),
        sa.Column("equipment_id", mysql.CHAR(36), sa.ForeignKey("equipments.id"), nullable=False),  # Renamed from element_id (migration 006)
        sa.Column("room_id", mysql.CHAR(36), sa.ForeignKey("rooms.id"), nullable=False),
        sa.Column("background_image_size", sa.JSON, nullable=True),
        sa.Column("background_image_path", mysql.CHAR(255), nullable=True),
        sa.Column("points_pt", sa.JSON, nullable=True, comment='Points in pixel coordinates as a 1-dimensional number array: [x1, y1, x2, y2, x3, y3, ...]'),  # Replaced bbox_pt/bbox_relative (migration 004)
        sa.UniqueConstraint("equipment_id", "room_id", name="uq_equipment_room"),
    )

    op.create_table(
        "floor_room_relation",
        sa.Column("id", mysql.CHAR(36), primary_key=True),
        sa.Column("floor_id", mysql.CHAR(36), sa.ForeignKey("floors.id"), nullable=False),
        sa.Column("room_id", mysql.CHAR(36), sa.ForeignKey("rooms.id"), nullable=False),
        sa.Column("background_image_size", sa.JSON, nullable=True),
        sa.Column("background_image_path", mysql.CHAR(255), nullable=True),
        sa.Column("points_pt", sa.JSON, nullable=True, comment='Points in pixel coordinates as a 1-dimensional number array: [x1, y1, x2, y2, x3, y3, ...]'),  # Replaced bbox_pt/bbox_relative (migration 004)
        sa.UniqueConstraint("floor_id", "room_id", name="uq_floor_room"),
    )

    # Indexes are already created automatically by unique=True, index=True in column definitions


def downgrade() -> None:
    # Drop all tables in reverse order
    op.drop_table("floor_room_relation")
    op.drop_table("equipment_room_relation")
    op.drop_table("equipment_figure_relation")
    op.drop_table("drawing_room_relation")
    op.drop_table("drawing_floor_relation")
    op.drop_table("drawing_figure_relation")
    op.drop_table("drawing_equipment_relation")
    op.drop_table("notifications")
    op.drop_table("drawings")
    op.drop_table("equipments")  # Fixed: was "elements"
    op.drop_table("table_figures")
    op.drop_table("rooms")
    op.drop_table("floors")
    op.drop_table("generations")
    op.drop_table("files")
    op.drop_table("building_job_relation")
    op.drop_table("job_user_relation")
    op.drop_table("jobs")
    op.drop_table("buildings")
    op.drop_table("users")
    op.drop_table("folders")
