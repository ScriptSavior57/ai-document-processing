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
    DRAWING_TYPE_JA_TO_EN = {
        "意匠図": "design",
        "構造図": "structure",
        "電気設備図": "electrical",
        "機械設備図": "mechanical",
        "その他": "other",
        "建築": "design",
        "電気": "electrical", 
        "機械": "mechanical",
        "設備": "mechanical",
        "構造": "structure",
    }


def create_mock_s3_response(relations_data: Dict[str, Any]) -> MagicMock:
    """S3レスポンスのモックを作成"""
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
    """サンプルのピクセル座標bboxを作成"""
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
    """サンプルの背景画像サイズを作成"""
    return {"width": 2000.0, "height": 1414.0}


def create_sample_relation(
    source_id: str = None,
    target_id: str = None,
    relation_type: str = "floor_to_room"
) -> Dict[str, Any]:
    """サンプルのリレーションデータを作成"""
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
    """サンプルのリレーションJSONを作成"""
    relations = []
    for i in range(num_relations):
        relations.append(create_sample_relation(relation_type=relation_type))
    
    return {
        "relation_type": relation_type,
        "relations": relations
    }


def assert_valid_uuid(uuid_string: str) -> bool:
    """UUIDが有効かどうかをチェック"""
    try:
        uuid.UUID(uuid_string, version=4)
        return True
    except (ValueError, TypeError):
        return False


def assert_bbox_structure(bbox: Dict[str, Any]) -> bool:
    """bboxの構造が正しいかチェック"""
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
    """相対座標が0-1の範囲内かチェック"""
    if not assert_bbox_structure(bbox_relative):
        return False
    
    for corner in ["top_left", "bottom_right"]:
        x = float(bbox_relative[corner]["x"])
        y = float(bbox_relative[corner]["y"])
        if not (0 <= x <= 1 and 0 <= y <= 1):
            return False
    
    return True


def validate_uploaded_drawing_type(drawing_type: str) -> bool:
    """uploaded_drawing_typeが有効かどうかをチェック"""
    if not isinstance(drawing_type, str):
        return False
    
    valid_types = ["design", "structure", "electrical", "mechanical", "other"]
    return drawing_type in valid_types


def map_japanese_drawing_type_to_english(japanese_type: str) -> str:
    """日本語のdrawing_typeを英語に変換"""
    if not isinstance(japanese_type, str):
        return "other"
    
    return DRAWING_TYPE_JA_TO_EN.get(japanese_type, "other")


def create_sample_entity_with_drawing_type(
    entity_type: str = "drawing",
    drawing_type: str = "design"
) -> Dict[str, Any]:
    """uploaded_drawing_typeを含むサンプルエンティティを作成"""
    base_entity = {
        "id": str(uuid.uuid4()),
        "name": f"Test {entity_type.capitalize()}",
        "uploaded_drawing_type": drawing_type
    }
    
    return base_entity


def create_sample_entities_all_types() -> List[Dict[str, Any]]:
    """全てのuploaded_drawing_typeのサンプルエンティティを作成"""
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
    """エンティティのuploaded_drawing_typeが一貫しているかチェック"""
    if "uploaded_drawing_type" not in entity:
        return False
    
    drawing_type = entity["uploaded_drawing_type"]
    
    # 基本バリデーション
    if not validate_uploaded_drawing_type(drawing_type):
        return False
    
    # 追加の整合性チェック（必要に応じて）
    # 例：特定のエンティティタイプに対する特定のdrawing_typeの制約など
    
    return True


def create_uploaded_drawing_type_test_data() -> Dict[str, Any]:
    """uploaded_drawing_typeのテスト用データセットを作成"""
    return {
        "valid_types": ["design", "structure", "electrical", "mechanical", "other"],
        "invalid_types": ["DESIGN", "Structure", "invalid", "", None, 123, "unknown"],
        "japanese_mappings": dict(DRAWING_TYPE_JA_TO_EN),
        "sample_entities": create_sample_entities_all_types()
    }


class MockS3Client:
    """S3クライアントのモッククラス"""
    
    def __init__(self):
        self.objects = {}
    
    def add_object(self, bucket: str, key: str, content: Dict[str, Any]):
        """オブジェクトを追加"""
        if bucket not in self.objects:
            self.objects[bucket] = {}
        self.objects[bucket][key] = content
    
    def get_object(self, Bucket: str, Key: str):
        """オブジェクトを取得"""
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
        """オブジェクト一覧を取得"""
        if Bucket not in self.objects:
            return {'Contents': []}
        
        contents = []
        for key in self.objects[Bucket]:
            if key.startswith(Prefix):
                contents.append({'Key': key})
        
        return {'Contents': contents}


# テスト用の定数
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
    "550e8400-e29b-41d4-a716-44665544000",  # 短い
    "550e8400-e29b-41d4-a716-446655440000-extra"  # 長い
]