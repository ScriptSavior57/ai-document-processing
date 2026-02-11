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
    db_url='sqlite:///test.db'  # SQLAlchemy用の有効なDB URL
)


@pytest.fixture
def mock_s3_client():
    """S3クライアントのモック"""
    return MagicMock(spec=boto3.client('s3'))


@pytest.fixture
def mock_db_session():
    """DBセッションのモック"""
    session = MagicMock()
    session.execute.return_value = MagicMock()
    return session


@pytest.fixture
def sample_batch5_relation():
    """Batch5形式のサンプルデータ"""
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
    """レガシー形式のサンプルデータ"""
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
    """プロジェクトモック"""
    project = MagicMock()
    project.id = "test-project-id"
    project.name = "Test Project"
    return project


@pytest.fixture
def valid_uuid():
    """有効なUUID"""
    return "550e8400-e29b-41d4-a716-446655440000"


@pytest.fixture
def invalid_uuid():
    """無効なUUID"""
    return "not-a-valid-uuid"


@pytest.fixture
def valid_uploaded_drawing_types():
    """有効なuploaded_drawing_typeのリスト"""
    return ["design", "structure", "electrical", "mechanical", "other"]


@pytest.fixture
def invalid_uploaded_drawing_types():
    """無効なuploaded_drawing_typeのリスト"""
    return ["DESIGN", "Structure", "invalid", "", None, 123, "unknown"]


@pytest.fixture
def japanese_to_english_mapping():
    """日本語から英語への変換マッピング"""
    try:
        from app.shared.constants import DRAWING_TYPE_JA_TO_EN
        return dict(DRAWING_TYPE_JA_TO_EN)
    except ImportError:
        # Fallback for test environment
        return {
            "意匠図": "design",
            "構造図": "structure",
            "電気設備図": "electrical",
            "機械設備図": "mechanical",
            "その他": "other",
            "建築": "design",
            "電気": "electrical",
            "機械": "mechanical",
            "設備": "mechanical",
            "構造": "structure",
        }


@pytest.fixture
def sample_drawing_entity():
    """サンプルのdrawingエンティティ"""
    return {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "name": "Test Drawing",
        "uploaded_drawing_type": "design"
    }


@pytest.fixture
def sample_floor_entity():
    """サンプルのfloorエンティティ"""
    return {
        "id": "550e8400-e29b-41d4-a716-446655440001",
        "name": "Test Floor",
        "uploaded_drawing_type": "structure"
    }


@pytest.fixture
def sample_room_entity():
    """サンプルのroomエンティティ"""
    return {
        "id": "550e8400-e29b-41d4-a716-446655440002",
        "name": "Test Room",
        "uploaded_drawing_type": "electrical"
    }


@pytest.fixture
def sample_figure_entity():
    """サンプルのfigureエンティティ"""
    return {
        "id": "550e8400-e29b-41d4-a716-446655440003",
        "name": "Test Figure",
        "uploaded_drawing_type": "mechanical"
    }


@pytest.fixture
def sample_element_entity():
    """サンプルのelementエンティティ"""
    return {
        "id": "550e8400-e29b-41d4-a716-446655440004",
        "name": "Test Element",
        "uploaded_drawing_type": "other"
    }
