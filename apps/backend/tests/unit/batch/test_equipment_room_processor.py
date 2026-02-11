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

equipment_room_scriptb_path = os.path.join(backend_dir, 'batch', 'equipment_room', 'scriptB.py')
spec = importlib.util.spec_from_file_location("equipment_room_scriptb", equipment_room_scriptb_path)
equipment_room_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(equipment_room_module)

# Import functions from the module
get_projects_from_db = equipment_room_module.get_projects_from_db
is_valid_uuid = equipment_room_module.is_valid_uuid
get_equipment_room_relations_from_s3 = equipment_room_module.get_equipment_room_relations_from_s3

def test_get_projects_from_db():
    """既存のget_projects_from_db関数をテスト"""
    # DBSessionを直接モック化
    original_dbsession = equipment_room_module.DBSession
    mock_session = MagicMock()
    mock_db_session_factory = MagicMock(return_value=mock_session)
    equipment_room_module.DBSession = mock_db_session_factory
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
        equipment_room_module.DBSession = original_dbsession

def test_is_valid_uuid():
    """is_valid_uuid関数をテスト"""
    assert is_valid_uuid("550e8400-e29b-41d4-a716-446655440000") is True
    assert is_valid_uuid("not-a-uuid") is False
    assert is_valid_uuid(None) is False
    print("test_is_valid_uuid PASSED")

if __name__ == "__main__":
    test_get_projects_from_db()
    test_is_valid_uuid()
    print("All tests passed!")
