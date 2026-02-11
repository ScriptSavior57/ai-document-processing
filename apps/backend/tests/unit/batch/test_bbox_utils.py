import os
import sys
from pathlib import Path

# Add backend directory to Python path
backend_dir = str(Path(__file__).parent.parent.parent.parent)
sys.path.insert(0, backend_dir)

# Direct import using importlib.util to avoid package name conflicts
# Note: This import must be AFTER sys.path manipulation to ensure the correct
# module resolution in CI environment. E402 is intentionally ignored here.
import importlib.util  # noqa: E402

bbox_utils_path = os.path.join(backend_dir, 'batch', 'utils.py')
spec = importlib.util.spec_from_file_location("utils", bbox_utils_path)
bbox_utils_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bbox_utils_module)
generate_deterministic_uuid = bbox_utils_module.generate_deterministic_uuid

def test_generate_deterministic_uuid_consistency():
    """同じ入力で同じUUIDが生成される"""
    project_id = "test-project"
    entity_id = "test-entity"

    uuid1 = generate_deterministic_uuid(project_id, entity_id)
    uuid2 = generate_deterministic_uuid(project_id, entity_id)

    assert uuid1 == uuid2
    print("test_generate_deterministic_uuid_consistency PASSED")

if __name__ == "__main__":
    test_generate_deterministic_uuid_consistency()
    print("All tests passed!")
