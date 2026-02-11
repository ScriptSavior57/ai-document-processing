import os
import sys
from unittest.mock import patch

# Ensure the backend directory is in Python path
current_file = os.path.abspath(__file__)
tests_dir = os.path.dirname(os.path.dirname(os.path.dirname(current_file)))  # tests/
backend_dir = os.path.dirname(tests_dir)  # apps/backend/

# Add backend directory to sys.path if not already present
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

# Also try adding the current working directory
# Note: This import must be AFTER sys.path manipulation to ensure the correct
# module resolution in CI environment. E402 is intentionally ignored here.
import pathlib  # noqa: E402

cwd = pathlib.Path.cwd()
if str(cwd) not in sys.path:
    sys.path.insert(0, str(cwd))

@patch.dict(os.environ, {
    'MYSQL_HOST': 'test-host',
    'MYSQL_USER': 'test-user',
    'MYSQL_PASSWORD': 'test-pass'
})
def test_config_from_environment():
    """環境変数から設定が正しく読み込まれることを確認"""
    # Debug: Print sys.path and check if batch module exists
    print(f"Current working directory: {os.getcwd()}")
    print(f"Backend directory: {backend_dir}")
    print(f"sys.path: {sys.path[:3]}...")  # Show first 3 entries

    # Check if batch directory exists
    batch_path = os.path.join(backend_dir, 'batch')
    print(f"Batch directory exists: {os.path.exists(batch_path)}")

    # Direct import to avoid package name conflicts
    batch_config_path = os.path.join(backend_dir, 'batch', 'batch_config.py')
    print(f"batch_config.py exists: {os.path.exists(batch_config_path)}")

    # Import the module directly
    import importlib.util
    spec = importlib.util.spec_from_file_location("batch_config", batch_config_path)
    batch_config_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(batch_config_module)

    config = batch_config_module.config

    assert config.mysql_host == 'test-host'
    assert config.mysql_user == 'test-user'
    assert config.mysql_password == 'test-pass'
    print("test_config_from_environment PASSED")

if __name__ == "__main__":
    test_config_from_environment()
    print("All tests passed!")
