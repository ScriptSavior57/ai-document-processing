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

floor_room_scriptb_path = os.path.join(backend_dir, 'batch', 'floor_room', 'scriptB.py')
spec = importlib.util.spec_from_file_location("floor_room_scriptb", floor_room_scriptb_path)
floor_room_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(floor_room_module)

# Import functions from the module
get_projects_from_db = floor_room_module.get_projects_from_db
is_valid_uuid = floor_room_module.is_valid_uuid
get_floor_room_relations_from_s3 = floor_room_module.get_floor_room_relations_from_s3

def test_get_projects_from_db_alternative():
    """代替のget_projects_from_db関数テスト"""
    # DBSessionを直接モック化
    original_dbsession = floor_room_module.DBSession
    mock_session = MagicMock()
    mock_db_session_factory = MagicMock(return_value=mock_session)
    floor_room_module.DBSession = mock_db_session_factory
    mock_project = MagicMock()
    mock_project.id = "alt-project-1"
    mock_project.name = "Alternative Test Project"
    mock_session.execute.return_value.scalars.return_value.all.return_value = [mock_project]

    try:
        projects = get_projects_from_db()

        assert len(projects) == 1
        assert projects[0]["id"] == "alt-project-1"
        mock_session.close.assert_called_once()
        print("test_get_projects_from_db_alternative PASSED")
    finally:
        # 元のDBSessionを復元
        floor_room_module.DBSession = original_dbsession

def test_is_valid_uuid_edge_cases():
    """UUID検証のエッジケースをテスト"""
    # 有効なUUID
    assert is_valid_uuid("550e8400-e29b-41d4-a716-446655440000") is True
    # 無効なケース
    assert is_valid_uuid("") is False
    assert is_valid_uuid("123") is False
    assert is_valid_uuid("not-a-uuid-at-all") is False
    assert is_valid_uuid(None) is False
    assert is_valid_uuid(123) is False  # 数値
    print("test_is_valid_uuid_edge_cases PASSED")

def test_get_floor_room_relations_empty_response():
    """S3からの空レスポンステスト"""
    # boto3.clientを直接モック化
    import boto3
    original_boto3_client = boto3.client
    mock_s3 = MagicMock()
    mock_boto3_client = MagicMock(return_value=mock_s3)
    boto3.client = mock_boto3_client

    # 空のコンテンツリスト
    mock_s3.list_objects_v2.return_value = {'Contents': []}

    try:
        relations = get_floor_room_relations_from_s3("empty-project")

        # 空の場合の期待される動作を確認
        # 実装によって None または空の辞書が返される可能性
        assert relations is None or relations == {}
        print("test_get_floor_room_relations_empty_response PASSED")
    finally:
        # 元のboto3.clientを復元
        boto3.client = original_boto3_client

if __name__ == "__main__":
    test_get_projects_from_db_alternative()
    test_is_valid_uuid_edge_cases()
    test_get_floor_room_relations_empty_response()
    print("All tests passed!")
