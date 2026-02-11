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

job_path = os.path.join(backend_dir, 'batch', 'job.py')
spec = importlib.util.spec_from_file_location("batch_job", job_path)
job_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(job_module)

# Import function from the module
run_batch5_job = job_module.run_batch5_job

# Mock the database and S3 dependencies
def test_run_batch5_job_success():
    """Test the successful execution of the batch 5 job."""
    # get_dbを直接モック化
    original_get_db = job_module.get_db
    mock_db_session = MagicMock()
    mock_get_db = MagicMock(return_value=iter([mock_db_session]))
    job_module.get_db = mock_get_db

    # boto3.clientを直接モック化
    import boto3
    original_boto3_client = boto3.client
    mock_s3 = MagicMock()
    mock_boto3_client = MagicMock(return_value=mock_s3)
    boto3.client = mock_boto3_client

    mock_generation = MagicMock()
    mock_generation.job_id = "test_project"  # Set the correct job_id
    mock_db_session.query.return_value.filter.return_value.first.return_value = mock_generation

    # Call the function
    project_id = "test_project"
    generation_id = "test_generation"

    # import_structured_data_from_s3も直接モック化
    original_import_func = job_module.import_structured_data_from_s3
    job_module.import_structured_data_from_s3 = MagicMock(return_value=True)

    try:
        success = run_batch5_job(project_id, generation_id)

        # Assertions
        assert success is True
        mock_generation.update_batch_status.assert_any_call(5, 'TRIGGERED')
        mock_generation.update_batch_status.assert_any_call(5, 'SUCCESS')
        print("test_run_batch5_job_success PASSED")
    finally:
        # 元の関数を復元
        job_module.get_db = original_get_db
        boto3.client = original_boto3_client
        job_module.import_structured_data_from_s3 = original_import_func

if __name__ == "__main__":
    test_run_batch5_job_success()
    print("All tests passed!")
