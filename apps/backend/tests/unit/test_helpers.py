"""
Test helper functions for batch5 unit tests
"""
import json
import uuid
from typing import Dict, Any, List
from unittest.mock import MagicMock

# Import actual constants instead of duplicating
try:
    from app.shared.constants import DRAWING_TYPE_JA_TO_EN, DrawingTypeEn
except ImportError:
    # Fallback for test environment
    DRAWING_TYPE_LEGACY_MAPPINGS = {
        "Design Drawing": "design",
        "Structural Drawing": "structure",
        "Electrical Equipment Drawing": "electrical",
        "Mechanical Equipment Drawing": "mechanical",
        "Other": "other",
        "Architecture": "design",
        "Electrical": "electrical", 
        "Mechanical": "mechanical",
        "Equipment": "mechanical",
        "Structure": "structure",
    }


def create_mock_s3_response(relations_data: Dict[str, Any]) -> MagicMock:
    """Create mock S3 response"""
    mock_response = MagicMock()
    mock_response.read.return_value = json.dumps(relations_data).encode('utf-8')
    return mock_response


def create_mock_project(project_id: str = None, name: str = "Test Project") -> MagicMock:
    """プロジェクトモックを作成"""
    project = MagicMock()
    project.id = project_id or str(uuid.uuid4())
    project.name = name
    return project


def create_sample_bbox_pt() -> Dict[str, Dict[str, float]]:
    """Create sample pixel coordinate bbox"""
    return {
        "top_left": {"x": 100.0, "y": 200.0},
        "bottom_right": {"x": 300.0, "y": 400.0}
    }


def create_sample_bbox_relative() -> Dict[str, Dict[str, float]]:
    """サンプルの相対座標bboxを作成"""
    return {
        "top_left": {"x": 0.05, "y": 0.14},
        "bottom_right": {"x": 0.15, "y": 0.28}
    }


def create_sample_background_image_size() -> Dict[str, float]:
    """Create sample background image size"""
    return {"width": 2000.0, "height": 1414.0}


def create_sample_relation(
    source_id: str = None,
    target_id: str = None,
    relation_type: str = "floor_to_room"
) -> Dict[str, Any]:
    """Create sample relation data"""
    return {
        "source_id": source_id or str(uuid.uuid4()),
        "target_id": target_id or str(uuid.uuid4()),
        "background_image_size": create_sample_background_image_size(),
        "background_image_path": f"P00001/extracted/floors/thumbnails/{source_id or 'test'}.png",
        "bbox_pt": create_sample_bbox_pt(),
        "bbox_relative": create_sample_bbox_relative()
    }


def create_sample_relations_json(
    relation_type: str = "floor_to_room",
    num_relations: int = 1
) -> Dict[str, Any]:
    """Create sample relation JSON"""
    relations = []
    for i in range(num_relations):
        relations.append(create_sample_relation(relation_type=relation_type))
    
    return {
        "relation_type": relation_type,
        "relations": relations
    }


def assert_valid_uuid(uuid_string: str) -> bool:
    """Check if UUID is valid"""
    try:
        uuid.UUID(uuid_string, version=4)
        return True
    except (ValueError, TypeError):
        return False


def assert_bbox_structure(bbox: Dict[str, Any]) -> bool:
    """Check if bbox structure is correct"""
    required_keys = ["top_left", "bottom_right"]
    if not all(key in bbox for key in required_keys):
        return False
    
    for corner in required_keys:
        if not isinstance(bbox[corner], dict):
            return False
        if not all(coord in bbox[corner] for coord in ["x", "y"]):
            return False
        try:
            float(bbox[corner]["x"])
            float(bbox[corner]["y"])
        except (TypeError, ValueError):
            return False
    
    return True


def assert_relative_coordinates(bbox_relative: Dict[str, Any]) -> bool:
    """Check if relative coordinates are within 0-1 range"""
    if not assert_bbox_structure(bbox_relative):
        return False
    
    for corner in ["top_left", "bottom_right"]:
        x = float(bbox_relative[corner]["x"])
        y = float(bbox_relative[corner]["y"])
        if not (0 <= x <= 1 and 0 <= y <= 1):
            return False
    
    return True


def validate_uploaded_drawing_type(drawing_type: str) -> bool:
    """Check if uploaded_drawing_type is valid"""
    if not isinstance(drawing_type, str):
        return False
    
    valid_types = ["design", "structure", "electrical", "mechanical", "other"]
    return drawing_type in valid_types


def map_drawing_type_to_english(drawing_type: str) -> str:
    """Convert drawing_type to English"""
    if not isinstance(drawing_type, str):
        return "other"
    
    return DRAWING_TYPE_LEGACY_MAPPINGS.get(drawing_type, "other")


def create_sample_entity_with_drawing_type(
    entity_type: str = "drawing",
    drawing_type: str = "design"
) -> Dict[str, Any]:
    """Create sample entity with uploaded_drawing_type"""
    base_entity = {
        "id": str(uuid.uuid4()),
        "name": f"Test {entity_type.capitalize()}",
        "uploaded_drawing_type": drawing_type
    }
    
    return base_entity


def create_sample_entities_all_types() -> List[Dict[str, Any]]:
    """Create sample entities for all uploaded_drawing_type values"""
    types = ["design", "structure", "electrical", "mechanical", "other"]
    entities = []
    
    for i, drawing_type in enumerate(types):
        entity = create_sample_entity_with_drawing_type(
            entity_type=f"entity_{i}",
            drawing_type=drawing_type
        )
        entities.append(entity)
    
    return entities


def assert_drawing_type_consistency(entity: Dict[str, Any]) -> bool:
    """Check if entity's uploaded_drawing_type is consistent"""
    if "uploaded_drawing_type" not in entity:
        return False
    
    drawing_type = entity["uploaded_drawing_type"]
    
    # Basic validation
    if not validate_uploaded_drawing_type(drawing_type):
        return False
    
    # Additional consistency checks (as needed)
    # Example: Constraints for specific drawing_type values for specific entity types
    
    return True


def create_uploaded_drawing_type_test_data() -> Dict[str, Any]:
    """Create test dataset for uploaded_drawing_type"""
    return {
        "valid_types": ["design", "structure", "electrical", "mechanical", "other"],
        "invalid_types": ["DESIGN", "Structure", "invalid", "", None, 123, "unknown"],
        "japanese_mappings": dict(DRAWING_TYPE_JA_TO_EN),
        "sample_entities": create_sample_entities_all_types()
    }


class MockS3Client:
    """Mock S3 client class"""
    
    def __init__(self):
        self.objects = {}
    
    def add_object(self, bucket: str, key: str, content: Dict[str, Any]):
        """Add object"""
        if bucket not in self.objects:
            self.objects[bucket] = {}
        self.objects[bucket][key] = content
    
    def get_object(self, Bucket: str, Key: str):
        """Get object"""
        if Bucket in self.objects and Key in self.objects[Bucket]:
            content = self.objects[Bucket][Key]
            mock_response = MagicMock()
            mock_response.read.return_value = json.dumps(content).encode('utf-8')
            return {'Body': mock_response}
        else:
            from botocore.exceptions import ClientError
            raise ClientError(
                error_response={'Error': {'Code': 'NoSuchKey'}},
                operation_name='GetObject'
            )
    
    def list_objects_v2(self, Bucket: str, Prefix: str = ""):
        """Get list of objects"""
        if Bucket not in self.objects:
            return {'Contents': []}
        
        contents = []
        for key in self.objects[Bucket]:
            if key.startswith(Prefix):
                contents.append({'Key': key})
        
        return {'Contents': contents}


# Test constants
VALID_UUIDS = [
    "550e8400-e29b-41d4-a716-446655440000",
    "6ba7b810-9dad-11d1-80b4-00c04fd430c8",
    "123e4567-e89b-12d3-a456-426614174000"
]

INVALID_UUIDS = [
    "not-a-uuid",
    "123456789",
    "",
    None,
    "550e8400-e29b-41d4-a716-44665544000",  # Too short
    "550e8400-e29b-41d4-a716-446655440000-extra"  # Too long
]