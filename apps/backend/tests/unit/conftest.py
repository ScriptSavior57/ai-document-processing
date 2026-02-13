"""
pytest configuration and shared fixtures for unit tests
"""
import pytest
import os
import sys
from pathlib import Path
from unittest.mock import MagicMock
import boto3

# Add backend directory to Python path for all tests
backend_dir = str(Path(__file__).parent.parent.parent)
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

# Add batch directory to Python path for batch tests
batch_dir = os.path.join(backend_dir, 'batch')
if batch_dir not in sys.path:
    sys.path.insert(0, batch_dir)

# Mock batch_config module to prevent import errors
sys.modules['batch_config'] = MagicMock()
sys.modules['batch_config'].config = MagicMock(
    AWS_REGION='us-east-1',
    S3_BUCKET='test-bucket',
    SQS_QUEUE_URL='https://sqs.us-east-1.amazonaws.com/123456789/test-queue',
    DYNAMODB_TABLE='test-table',
    db_url='sqlite:///test.db'  # Valid DB URL for SQLAlchemy
)


@pytest.fixture
def mock_s3_client():
    """Mock S3 client"""
    return MagicMock(spec=boto3.client('s3'))


@pytest.fixture
def mock_db_session():
    """Mock DB session"""
    session = MagicMock()
    session.execute.return_value = MagicMock()
    return session


@pytest.fixture
def sample_batch5_relation():
    """Sample data in Batch5 format"""
    return {
        "relation_type": "floor_to_room",
        "relations": [{
            "source_id": "floor-uuid",
            "target_id": "room-uuid",
            "background_image_size": {"width": 2000, "height": 1414},
            "bbox_pt": {
                "top_left": {"x": 100, "y": 200},
                "bottom_right": {"x": 300, "y": 400}
            },
            "bbox_relative": {
                "top_left": {"x": 0.05, "y": 0.14},
                "bottom_right": {"x": 0.15, "y": 0.28}
            }
        }]
    }


@pytest.fixture
def sample_legacy_relation():
    """Sample data in legacy format"""
    return {
        "relation_type": "floors_to_rooms",
        "relations": [{
            "floor_id": "F001",
            "room_id": "R001",
            "bbox": {
                "x": 100,
                "y": 200,
                "width": 200,
                "height": 200
            },
            "thumbnail_path": "old/path/to/thumbnail.png"
        }]
    }


@pytest.fixture
def mock_project():
    """Project mock"""
    project = MagicMock()
    project.id = "test-project-id"
    project.name = "Test Project"
    return project


@pytest.fixture
def valid_uuid():
    """Valid UUID"""
    return "550e8400-e29b-41d4-a716-446655440000"


@pytest.fixture
def invalid_uuid():
    """Invalid UUID"""
    return "not-a-valid-uuid"


@pytest.fixture
def valid_uploaded_drawing_types():
    """List of valid uploaded_drawing_type values"""
    return ["design", "structure", "electrical", "mechanical", "other"]


@pytest.fixture
def invalid_uploaded_drawing_types():
    """List of invalid uploaded_drawing_type values"""
    return ["DESIGN", "Structure", "invalid", "", None, 123, "unknown"]


@pytest.fixture
def japanese_to_english_mapping():
    """Legacy type to English conversion mapping"""
    try:
        from app.shared.constants import DRAWING_TYPE_LEGACY_MAPPINGS
        return dict(DRAWING_TYPE_LEGACY_MAPPINGS)
    except ImportError:
        # Fallback for test environment
        return {
            "Design Drawing": "design",
            "Structural Drawing": "structure",
            "Electrical Equipment Drawing": "electrical",
            "Mechanical Equipment Drawing": "mechanical",
            "Other": "other",
            "Architecture": "design",
            "Electrical": "electrical",
            "Mechanical": "mechanical",
            "Equipment": "mechanical",
            "Structure": "structure",
        }


@pytest.fixture
def sample_drawing_entity():
    """Sample drawing entity"""
    return {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "name": "Test Drawing",
        "uploaded_drawing_type": "design"
    }


@pytest.fixture
def sample_floor_entity():
    """Sample floor entity"""
    return {
        "id": "550e8400-e29b-41d4-a716-446655440001",
        "name": "Test Floor",
        "uploaded_drawing_type": "structure"
    }


@pytest.fixture
def sample_room_entity():
    """Sample room entity"""
    return {
        "id": "550e8400-e29b-41d4-a716-446655440002",
        "name": "Test Room",
        "uploaded_drawing_type": "electrical"
    }


@pytest.fixture
def sample_figure_entity():
    """Sample figure entity"""
    return {
        "id": "550e8400-e29b-41d4-a716-446655440003",
        "name": "Test Figure",
        "uploaded_drawing_type": "mechanical"
    }


@pytest.fixture
def sample_element_entity():
    """Sample element entity"""
    return {
        "id": "550e8400-e29b-41d4-a716-446655440004",
        "name": "Test Element",
        "uploaded_drawing_type": "other"
    }
