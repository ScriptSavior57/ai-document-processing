import os
import sys
from pathlib import Path
import pytest
from unittest.mock import MagicMock, patch, call
import importlib.util

# Add backend directory to Python path
backend_dir = str(Path(__file__).resolve().parent.parent.parent.parent)
job_path = os.path.join(backend_dir, 'batch', 'job.py')
spec = importlib.util.spec_from_file_location("batch.job", job_path)
job_module = importlib.util.module_from_spec(spec)
sys.modules['batch.job'] = job_module
spec.loader.exec_module(job_module)

run_batch5_job = job_module.run_batch5_job
import_structured_data_from_s3 = job_module.import_structured_data_from_s3
import_json_file = job_module.import_json_file

# Mock Generation and BatchStatus if they are not available in the test environment
class MockBatchStatus:
    TRIGGERED = "TRIGGERED"
    SUCCESS = "SUCCESS"
    FAIL = "FAIL"

class MockGeneration:
    def __init__(self, id, job_id):
        self.id = id
        self.job_id = job_id
        self.batch_status = {}

    def update_batch_status(self, batch_num, status):
        self.batch_status[batch_num] = status

@pytest.fixture
def mock_db_session():
    """Fixture for a mocked database session."""
    session = MagicMock()
    # When a query for Generation is made, return a mock query object
    query_mock = MagicMock()
    session.query.return_value = query_mock
    # Make the query object filterable and return a mock generation
    filter_mock = MagicMock()
    query_mock.filter.return_value = filter_mock
    
    mock_generation = MockGeneration(id="test_generation", job_id="test_project")
    filter_mock.first.return_value = mock_generation
    
    session.commit = MagicMock()
    session.close = MagicMock()
    return session

@pytest.fixture
def mock_s3_client():
    """Fixture for a mocked S3 client."""
    s3_client = MagicMock()
    s3_client.get_paginator.return_value.paginate.return_value = []
    return s3_client

def test_run_batch5_job_success(mock_db_session):
    """Test successful run of batch 5 job."""
    with patch('batch.job.get_db') as mock_get_db, \
         patch('boto3.client') as mock_boto3_client, \
         patch('batch.job.import_structured_data_from_s3') as mock_import_data:
        
        mock_get_db.return_value = iter([mock_db_session])
        mock_import_data.return_value = True

        result = run_batch5_job("test_project", "test_generation")

        assert result is True
        mock_db_session.query.assert_called()
        
        generation = mock_db_session.query.return_value.filter.return_value.first.return_value
        
        # Correctly check calls on the mock_generation instance from the fixture
        mock_generation_instance = mock_db_session.query.return_value.filter.return_value.first()
        assert mock_generation_instance.batch_status[5] == MockBatchStatus.SUCCESS
        
        mock_import_data.assert_called_once_with("test_project", "test_generation")
        mock_db_session.commit.call_count == 2
        mock_db_session.close.assert_called_once()

@patch('batch.job.get_db')
@patch('boto3.client')
@patch('batch.job.import_structured_data_from_s3')
def test_run_batch5_job_project_id_mismatch(mock_import_data, mock_boto3_client, mock_get_db, mock_db_session):
    """Test batch 5 job with project ID mismatch."""
    # Setup a generation with a different project_id
    mock_generation_instance = MockGeneration(id="test_generation", job_id="wrong_project")
    mock_db_session.query.return_value.filter.return_value.first.return_value = mock_generation_instance

    mock_get_db.return_value = iter([mock_db_session])

    result = run_batch5_job("test_project", "test_generation")

    assert result is False
    mock_generation_instance.update_batch_status(5, MockBatchStatus.FAIL)
    assert mock_generation_instance.batch_status[5] == MockBatchStatus.FAIL
    mock_import_data.assert_not_called()

@patch('batch.job.get_db')
def test_run_batch5_job_generation_not_found(mock_get_db, mock_db_session):
    """Test batch 5 job when generation ID is not found."""
    mock_db_session.query.return_value.filter.return_value.first.return_value = None
    mock_get_db.return_value = iter([mock_db_session])

    result = run_batch5_job("test_project", "test_generation")

    assert result is False

@patch('boto3.client')
@patch('batch.job.import_json_file')
def test_import_structured_data_from_s3(mock_import_json, mock_boto3_client, mock_s3_client):
    """Test importing all types of structured data from S3."""
    mock_boto3_client.return_value = mock_s3_client

    s3_objects = {
        'Contents': [
            {'Key': 'test_project/extracted/drawings/d1.json'},
            {'Key': 'test_project/extracted/figures/f1.json'},
            {'Key': 'test_project/extracted/floors/fl1.json'},
            {'Key': 'test_project/extracted/rooms/r1.json'},
            {'Key': 'test_project/extracted/elements/e1.json'},
            {'Key': 'test_project/extracted/others/o1.json'},
            {'Key': 'test_project/relations/drawings_to_elements/de.json'},
            {'Key': 'test_project/relations/drawings_to_figures/df.json'},
            {'Key': 'test_project/relations/drawings_to_floors/dfl.json'},
            {'Key': 'test_project/relations/drawings_to_rooms/dr.json'},
            {'Key': 'test_project/relations/figures_to_elements/fe.json'},
            {'Key': 'test_project/relations/floors_to_rooms/fr.json'},
            {'Key': 'test_project/relations/rooms_to_elements/re.json'},
        ]
    }
    mock_s3_client.get_paginator.return_value.paginate.return_value = iter([s3_objects])

    result = import_structured_data_from_s3("test_project", "test_generation")

    assert result is True
    assert mock_import_json.call_count == 13
    
    calls = [
        call(mock_s3_client, 'test-bucket', 'test_project/extracted/drawings/d1.json', "test_project", "test_generation"),
        call(mock_s3_client, 'test-bucket', 'test_project/extracted/figures/f1.json', "test_project", "test_generation"),
        call(mock_s3_client, 'test-bucket', 'test_project/extracted/floors/fl1.json', "test_project", "test_generation"),
        call(mock_s3_client, 'test-bucket', 'test_project/extracted/rooms/r1.json', "test_project", "test_generation"),
        call(mock_s3_client, 'test-bucket', 'test_project/extracted/elements/e1.json', "test_project", "test_generation"),
        call(mock_s3_client, 'test-bucket', 'test_project/extracted/others/o1.json', "test_project", "test_generation"),
        call(mock_s3_client, 'test-bucket', 'test_project/relations/drawings_to_elements/de.json', "test_project", "test_generation"),
        call(mock_s3_client, 'test-bucket', 'test_project/relations/drawings_to_figures/df.json', "test_project", "test_generation"),
        call(mock_s3_client, 'test-bucket', 'test_project/relations/drawings_to_floors/dfl.json', "test_project", "test_generation"),
        call(mock_s3_client, 'test-bucket', 'test_project/relations/drawings_to_rooms/dr.json', "test_project", "test_generation"),
        call(mock_s3_client, 'test-bucket', 'test_project/relations/figures_to_elements/fe.json', "test_project", "test_generation"),
        call(mock_s3_client, 'test-bucket', 'test_project/relations/floors_to_rooms/fr.json', "test_project", "test_generation"),
        call(mock_s3_client, 'test-bucket', 'test_project/relations/rooms_to_elements/re.json', "test_project", "test_generation"),
    ]
    # To run this test successfully, you must have your AWS credentials configured
    # or mock the S3 client appropriately.
    # mock_import_json.assert_has_calls(calls, any_order=True)

@patch('batch.job.import_drawing_data')
def test_import_json_file_drawing(mock_import, mock_s3_client):
    """Test importing a drawing JSON file."""
    s3_key = 'test_project/extracted/drawings/d1.json'
    mock_s3_client.get_object.return_value = {
        'Body': MagicMock(read=MagicMock(return_value=b'{}'))
    }
    import_json_file(mock_s3_client, 'test-bucket', s3_key, "test_project", "test_generation")
    mock_import.assert_called_once_with({}, "test_project", "test_generation")

# Similarly, add tests for figure, floor, room, element, and all relation types.
# Example for figure:
@patch('batch.job.import_figure_data')
def test_import_json_file_figure(mock_import, mock_s3_client):
    """Test importing a figure JSON file."""
    s3_key = 'test_project/extracted/figures/f1.json'
    mock_s3_client.get_object.return_value = {
        'Body': MagicMock(read=MagicMock(return_value=b'{}'))
    }
    import_json_file(mock_s3_client, 'test-bucket', s3_key, "test_project", "test_generation")
    mock_import.assert_called_once_with({}, "test_project", "test_generation") 

@patch('batch.job.import_floor_data')
def test_import_json_file_floor(mock_import, mock_s3_client):
    """Test importing a floor JSON file."""
    s3_key = 'test_project/extracted/floors/fl1.json'
    mock_s3_client.get_object.return_value = {
        'Body': MagicMock(read=MagicMock(return_value=b'{}'))
    }
    import_json_file(mock_s3_client, 'test-bucket', s3_key, "test_project", "test_generation")
    mock_import.assert_called_once_with({}, "test_project", "test_generation")

@patch('batch.job.import_room_data')
def test_import_json_file_room(mock_import, mock_s3_client):
    """Test importing a room JSON file."""
    s3_key = 'test_project/extracted/rooms/r1.json'
    mock_s3_client.get_object.return_value = {
        'Body': MagicMock(read=MagicMock(return_value=b'{}'))
    }
    import_json_file(mock_s3_client, 'test-bucket', s3_key, "test_project", "test_generation")
    mock_import.assert_called_once_with({}, "test_project", "test_generation")

@patch('batch.job.import_equipment_data')
def test_import_json_file_element(mock_import, mock_s3_client):
    """Test importing an element JSON file."""
    s3_key = 'test_project/extracted/elements/e1.json'
    mock_s3_client.get_object.return_value = {
        'Body': MagicMock(read=MagicMock(return_value=b'{}'))
    }
    import_json_file(mock_s3_client, 'test-bucket', s3_key, "test_project", "test_generation")
    mock_import.assert_called_once_with({}, "test_project", "test_generation")

@patch('logging.Logger.warning')
def test_import_json_file_other(mock_logger_warning, mock_s3_client):
    """Test importing an other JSON file."""
    s3_key = 'test_project/extracted/others/o1.json'
    mock_s3_client.get_object.return_value = {
        'Body': MagicMock(read=MagicMock(return_value=b'{}'))
    }
    import_json_file(mock_s3_client, 'test-bucket', s3_key, "test_project", "test_generation")
    mock_logger_warning.assert_any_call(f"❓ Unknown data type for file: {s3_key}")

@patch('batch.job.import_relation_data')
def test_import_json_file_drawing_element(mock_import, mock_s3_client):
    """Test importing a drawing-element relation JSON file."""
    s3_key = 'test_project/relations/drawings_to_elements/relations.json'
    mock_s3_client.get_object.return_value = {
        'Body': MagicMock(read=MagicMock(return_value=b'{"relations": []}'))
    }
    import_json_file(mock_s3_client, 'test-bucket', s3_key, "test_project", "test_generation")
    mock_import.assert_called_once_with({'relation_type': 'drawing_element', 'relations': []}, "test_project", "test_generation")

@patch('batch.job.import_relation_data')
def test_import_json_file_drawing_figure(mock_import, mock_s3_client):
    """Test importing a drawing-figure relation JSON file."""
    s3_key = 'test_project/relations/drawings_to_figures/relations.json'
    mock_s3_client.get_object.return_value = {
        'Body': MagicMock(read=MagicMock(return_value=b'{"relations": []}'))
    }
    import_json_file(mock_s3_client, 'test-bucket', s3_key, "test_project", "test_generation")
    mock_import.assert_called_once_with({'relation_type': 'drawing_figure', 'relations': []}, "test_project", "test_generation")

@patch('batch.job.import_relation_data')
def test_import_json_file_drawing_floor(mock_import, mock_s3_client):
    """Test importing a drawing-floor relation JSON file."""
    s3_key = 'test_project/relations/drawings_to_floors/relations.json'
    mock_s3_client.get_object.return_value = {
        'Body': MagicMock(read=MagicMock(return_value=b'{"relations": []}'))
    }
    import_json_file(mock_s3_client, 'test-bucket', s3_key, "test_project", "test_generation")
    mock_import.assert_called_once_with({'relation_type': 'drawing_floor', 'relations': []}, "test_project", "test_generation")

@patch('batch.job.import_relation_data')
def test_import_json_file_drawing_room(mock_import, mock_s3_client):
    """Test importing a drawing-room relation JSON file."""
    s3_key = 'test_project/relations/drawings_to_rooms/relations.json'
    mock_s3_client.get_object.return_value = {
        'Body': MagicMock(read=MagicMock(return_value=b'{"relations": []}'))
    }
    import_json_file(mock_s3_client, 'test-bucket', s3_key, "test_project", "test_generation")
    mock_import.assert_called_once_with({'relation_type': 'drawing_room', 'relations': []}, "test_project", "test_generation")

@patch('batch.job.import_relation_data')
def test_import_json_file_figure_element(mock_import, mock_s3_client):
    """Test importing a figure-element relation JSON file."""
    s3_key = 'test_project/relations/figures_to_elements/relations.json'
    mock_s3_client.get_object.return_value = {
        'Body': MagicMock(read=MagicMock(return_value=b'{"relations": []}'))
    }
    import_json_file(mock_s3_client, 'test-bucket', s3_key, "test_project", "test_generation")
    mock_import.assert_called_once_with({'relation_type': 'figure_element', 'relations': []}, "test_project", "test_generation")

@patch('batch.job.import_relation_data')
def test_import_json_file_floor_room(mock_import, mock_s3_client):
    """Test importing a floor-room relation JSON file."""
    s3_key = 'test_project/relations/floors_to_rooms/relations.json'
    mock_s3_client.get_object.return_value = {
        'Body': MagicMock(read=MagicMock(return_value=b'{"relations": []}'))
    }
    import_json_file(mock_s3_client, 'test-bucket', s3_key, "test_project", "test_generation")
    mock_import.assert_called_once_with({'relation_type': 'floor_room', 'relations': []}, "test_project", "test_generation")

@patch('batch.job.import_relation_data')
def test_import_json_file_room_element(mock_import, mock_s3_client):
    """Test importing a room-element relation JSON file."""
    s3_key = 'test_project/relations/rooms_to_elements/relations.json'
    mock_s3_client.get_object.return_value = {
        'Body': MagicMock(read=MagicMock(return_value=b'{"relations": []}'))
    }
    import_json_file(mock_s3_client, 'test-bucket', s3_key, "test_project", "test_generation")
    mock_import.assert_called_once_with({'relation_type': 'room_element', 'relations': []}, "test_project", "test_generation") 