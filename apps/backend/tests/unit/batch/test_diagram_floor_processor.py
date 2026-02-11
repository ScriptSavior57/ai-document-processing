import json
import os
import sys
from pathlib import Path
from unittest.mock import MagicMock

# Add backend directory to Python path
backend_dir = str(Path(__file__).parent.parent.parent.parent)
sys.path.insert(0, backend_dir)

# Direct import using importlib.util to avoid package name conflicts
# Note: This import must be AFTER sys.path manipulation to ensure the correct
# module resolution in CI environment. E402 is intentionally ignored here.
import importlib.util  # noqa: E402

drawing_floor_scriptb_path = os.path.join(backend_dir, 'batch', 'drawing_floor', 'scriptB.py')
spec = importlib.util.spec_from_file_location("drawing_floor_scriptb", drawing_floor_scriptb_path)
drawing_floor_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(drawing_floor_module)

# Import functions from the module
get_projects_from_db = drawing_floor_module.get_projects_from_db
is_valid_uuid = drawing_floor_module.is_valid_uuid
get_drawing_floor_relations_from_s3 = drawing_floor_module.get_drawing_floor_relations_from_s3
migrate_drawing_floor_relations_to_db = drawing_floor_module.migrate_drawing_floor_relations_to_db

def test_get_projects_from_db():
    """既存のget_projects_from_db関数をテスト"""
    # DBSessionを直接モック化
    original_dbsession = drawing_floor_module.DBSession
    mock_session = MagicMock()
    mock_db_session_factory = MagicMock(return_value=mock_session)
    drawing_floor_module.DBSession = mock_db_session_factory
    mock_project = MagicMock()
    mock_project.id = "project-1"
    mock_project.name = "Test Project"
    mock_session.execute.return_value.scalars.return_value.all.return_value = [mock_project]

    try:
        projects = get_projects_from_db()

        assert len(projects) == 1
        assert projects[0]["id"] == "project-1"
        mock_session.close.assert_called_once()
        print("test_get_projects_from_db PASSED")
    finally:
        # 元のDBSessionを復元
        drawing_floor_module.DBSession = original_dbsession

def test_is_valid_uuid():
    """is_valid_uuid関数をテスト"""
    assert is_valid_uuid("550e8400-e29b-41d4-a716-446655440000") is True
    assert is_valid_uuid("not-a-uuid") is False
    assert is_valid_uuid(None) is False
    print("test_is_valid_uuid PASSED")

def test_get_drawing_floor_relations_from_s3_success():
    """S3からのデータ取得成功時をテスト"""
    # boto3.clientを直接モック化
    import boto3
    original_boto3_client = boto3.client
    mock_s3 = MagicMock()
    mock_boto3_client = MagicMock(return_value=mock_s3)
    boto3.client = mock_boto3_client

    mock_s3.list_objects_v2.return_value = {
        'Contents': [{'Key': 'project-1/relations/drawing_to_floor/relations.json'}]
    }
    mock_s3.get_object.return_value = {
        'Body': MagicMock(read=MagicMock(return_value=json.dumps({"relation_type": "diagrams_to_floors", "relations": ["test"]}).encode('utf-8')))
    }

    try:
        relations = get_drawing_floor_relations_from_s3("project-1")

        assert relations is not None
        assert relations["relations"] == ["test"]
        print("test_get_drawing_floor_relations_from_s3_success PASSED")
    finally:
        # 元のboto3.clientを復元
        boto3.client = original_boto3_client

if __name__ == "__main__":
    test_get_projects_from_db()
    test_is_valid_uuid()
    test_get_drawing_floor_relations_from_s3_success()
    print("All tests passed!")
