import sys
import os

# Add the root folder of your project to sys.path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from apps.backend.batch import upload_json as up

from apps.backend.batch.upload_json import upload_file, BUCKET, s3, get_s3_subfolder

import pytest


import pytest
from unittest.mock import patch
from botocore.exceptions import ClientError


@pytest.mark.parametrize("filename,expected_subfolder", [
    ("drawings_to_floors.json", "relations/drawings_to_floors"),
    ("drawings_to_rooms.json", "relations/drawings_to_rooms"),
    ("floors_to_rooms.json", "relations/floors_to_rooms"),
    ("rooms_to_elements.json", "relations/rooms_to_elements"),
    ("drawings_to_figures.json", "relations/drawings_to_figures"),
    ("figures_to_elements.json", "relations/figures_to_elements"),
    ("drawings_to_elements.json", "relations/drawings_to_elements"),
    ("unknown_to_unknown.json", "relations/others"),
    ("drawing_sample.json", "extracted/drawings"),
    ("figure_sample.json", "extracted/figures"),
    ("floor_plan.json", "extracted/floors"),
    ("room_layout.json", "extracted/rooms"),
    ("element_list.json", "extracted/elements"),
    ("image_drawings_to_figures.png", "thumbnail_images/drawings_to_figures"),
    ("image_figures_to_elements.png", "thumbnail_images/figures_to_elements"),
    ("image_drawings_to_elements.png", "thumbnail_images/drawings_to_elements"),
    ("image_unknown.png", "thumbnail_images/others"),
    ("metadata.json", "."),
    ("random_file.json", "extracted/others"),
])
def test_get_s3_subfolder(filename, expected_subfolder):
    assert up.get_s3_subfolder(filename) == expected_subfolder


# Test for successful upload_file call
def test_upload_file_success():
    local_path = 'testfile.txt'
    s3_key = '2025-05-16/project123/extracted/drawings/testfile.txt'

    with patch('apps.backend.batch.upload_json.s3.upload_file', return_value=None) as mock_upload:
        up.upload_file(local_path, s3_key)
        mock_upload.assert_called_once_with(local_path, up.BUCKET, s3_key)


# Test for upload_file raising ClientError
def test_upload_file_failure():
    local_path = 'testfile.txt'
    s3_key = '2025-05-16/project123/extracted/drawings/testfile.txt'

    error_response = {'Error': {'Code': '500', 'Message': 'InternalError'}}
    client_error = ClientError(error_response, 'UploadFile')

    with patch('apps.backend.batch.upload_json.s3.upload_file', side_effect=client_error) as mock_upload:
        up.upload_file(local_path, s3_key)
        mock_upload.assert_called_once_with(local_path, up.BUCKET, s3_key)
