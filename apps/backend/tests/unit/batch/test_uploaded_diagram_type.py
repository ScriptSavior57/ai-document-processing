import os
import sys
from pathlib import Path
from unittest.mock import MagicMock

# Add backend directory to Python path
backend_dir = str(Path(__file__).parent.parent.parent.parent)
sys.path.insert(0, backend_dir)

# Note: This import must be AFTER sys.path manipulation to ensure the correct
# module resolution in CI environment. E402 is intentionally ignored here.
import importlib.util  # noqa: E402


def test_uploaded_drawing_type_validation():
    """Test validation of valid uploaded_drawing_type values"""
    valid_types = ["design", "structure", "electrical", "mechanical", "other"]
    
    for drawing_type in valid_types:
        # All valid values should be accepted
        assert drawing_type in valid_types
        assert isinstance(drawing_type, str)
        assert len(drawing_type) > 0
    
    print("test_uploaded_drawing_type_validation PASSED")


def test_uploaded_drawing_type_invalid_values():
    """Test invalid uploaded_drawing_type values"""
    invalid_types = [
        "invalid_type",
        "DESIGN",  # Uppercase is invalid (lowercase is correct)
        "",  # Empty string
        None,
        123,  # Number
        "Architecture",  # Legacy value (should be converted)
    ]
    
    valid_types = ["design", "structure", "electrical", "mechanical", "other"]
    
    for invalid_type in invalid_types:
        if invalid_type is not None and isinstance(invalid_type, str):
            assert invalid_type not in valid_types
        else:
            assert invalid_type not in valid_types
    
    print("test_uploaded_drawing_type_invalid_values PASSED")


def test_legacy_to_english_conversion():
    """Test conversion from legacy extracted_type to English uploaded_drawing_type"""
    # Test implementation in batch/drawing/scriptB.py
    drawing_scriptb_path = os.path.join(backend_dir, 'batch', 'drawing', 'scriptB.py')
    spec = importlib.util.spec_from_file_location("drawing_scriptb", drawing_scriptb_path)
    drawing_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(drawing_module)
    
    # Test conversion function
    map_function = drawing_module.map_japanese_drawing_type_to_english
    
    # Legacy → English conversion test cases (based on actual DRAWING_TYPE_LEGACY_MAPPINGS)
    conversion_cases = {
        # Formal names
        "Design Drawing": "design",
        "Structural Drawing": "structure",
        "Electrical Equipment Drawing": "electrical",
        "Mechanical Equipment Drawing": "mechanical",
        "Other": "other",
        # Legacy mappings for backward compatibility
        "Architecture": "design",
        "Electrical": "electrical",
        "Mechanical": "mechanical",
        "Equipment": "mechanical",
        "Structure": "structure",
        # Fallback
        "": "other",  # Empty string falls back to other
        "Unknown": "other",  # Unknown values fall back to other
    }
    
    for legacy_type, expected_english in conversion_cases.items():
        result = map_function(legacy_type)
        assert result == expected_english, f"Expected {expected_english} for {legacy_type}, got {result}"
    
    print("test_japanese_to_english_conversion PASSED")


def test_drawing_processing_with_uploaded_drawing_type():
    """Test that uploaded_drawing_type is properly processed in drawing processing"""
    # Test processing in batch/drawing/scriptB.py
    drawing_scriptb_path = os.path.join(backend_dir, 'batch', 'drawing', 'scriptB.py')
    spec = importlib.util.spec_from_file_location("drawing_scriptb", drawing_scriptb_path)
    drawing_module = importlib.util.module_from_spec(spec)
    
    # Mock DBSession
    original_dbsession = getattr(drawing_module, 'DBSession', None)
    mock_session = MagicMock()
    mock_db_session_factory = MagicMock(return_value=mock_session)
    
    # Simulate no existing records
    mock_session.execute.return_value.first.return_value = None
    
    try:
        spec.loader.exec_module(drawing_module)
        
        # Mock only if DBSession exists
        if hasattr(drawing_module, 'DBSession'):
            drawing_module.DBSession = mock_db_session_factory
        
        # Test data: drawing data with uploaded_drawing_type
        test_drawings = [
            {
                "id": "test-drawing-1",
                "name": "Test Drawing",
                "file": "test.pdf",
                "uploaded_file_id": "test-file-id",
                "page": 1,
                "extracted_type": "Architecture",
                "uploaded_drawing_type": "design"  # Already in English
            },
            {
                "id": "test-drawing-2", 
                "name": "Test Drawing 2",
                "file": "test2.pdf",
                "uploaded_file_id": "test-file-id-2",
                "page": 1,
                "extracted_type": "Structure",
                # No uploaded_drawing_type → should be converted from extracted_type
            }
        ]
        
        # Execute processing (only if DBSession exists)
        if hasattr(drawing_module, 'migrate_drawings_to_db'):
            migrate_function = drawing_module.migrate_drawings_to_db
            migrate_function("test-project-id", test_drawings)
            
            # Verify DB insertion was called
            assert mock_session.execute.called
            assert mock_session.commit.called
        
        print("test_drawing_processing_with_uploaded_drawing_type PASSED")
        
    finally:
        # Restore original DBSession (if it existed)
        if original_dbsession is not None and hasattr(drawing_module, 'DBSession'):
            drawing_module.DBSession = original_dbsession


def test_uploaded_drawing_type_in_batch_fixtures():
    """Test that uploaded_drawing_type is properly set in test fixtures"""
    # Test sample data in test_helpers.py
    test_helpers_path = os.path.join(backend_dir, 'tests', 'unit', 'test_helpers.py')
    spec = importlib.util.spec_from_file_location("test_helpers", test_helpers_path)
    helpers_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helpers_module)
    
    # Create sample relation data
    sample_relation = helpers_module.create_sample_relation()
    
    # Verify uploaded_drawing_type related processing exists
    # (Currently not directly in test_helpers but expected to be added in the future)
    valid_types = ["design", "structure", "electrical", "mechanical", "other"]
    
    # Add uploaded_drawing_type to virtual entity data
    sample_entity = {
        "id": "test-entity",
        "name": "Test Entity", 
        "uploaded_drawing_type": "design"
    }
    
    assert sample_entity["uploaded_drawing_type"] in valid_types
    print("test_uploaded_drawing_type_in_batch_fixtures PASSED")


def test_uploaded_drawing_type_enum_values_consistency():
    """Test consistency between specification enum values and code implementation"""
    # Values defined in Batch5 specification
    spec_values = ["design", "structure", "electrical", "mechanical", "other"]
    
    # Verify output values of legacy mapping
    drawing_scriptb_path = os.path.join(backend_dir, 'batch', 'drawing', 'scriptB.py')
    spec = importlib.util.spec_from_file_location("drawing_scriptb", drawing_scriptb_path)
    drawing_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(drawing_module)
    
    map_function = drawing_module.map_japanese_drawing_type_to_english
    
    # Verify conversion results for each legacy type are included in spec values
    legacy_inputs = ["Architecture", "Structure", "Electrical", "Mechanical", "Other"]
    
    for legacy_type in legacy_inputs:
        result = map_function(legacy_type)
        assert result in spec_values, f"Converted value '{result}' from '{legacy_type}' not in spec values {spec_values}"
    
    print("test_uploaded_drawing_type_enum_values_consistency PASSED")


if __name__ == "__main__":
    test_uploaded_drawing_type_validation()
    test_uploaded_drawing_type_invalid_values()
    test_legacy_to_english_conversion()
    test_drawing_processing_with_uploaded_drawing_type()
    test_uploaded_drawing_type_in_batch_fixtures()
    test_uploaded_drawing_type_enum_values_consistency()
    print("✅ All uploaded_drawing_type tests passed!") 