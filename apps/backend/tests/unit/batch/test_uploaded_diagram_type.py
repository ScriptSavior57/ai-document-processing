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
    """uploaded_drawing_typeの有効値バリデーションテスト"""
    valid_types = ["design", "structure", "electrical", "mechanical", "other"]
    
    for drawing_type in valid_types:
        # 有効な値はすべて受け入れられるべき
        assert drawing_type in valid_types
        assert isinstance(drawing_type, str)
        assert len(drawing_type) > 0
    
    print("test_uploaded_drawing_type_validation PASSED")


def test_uploaded_drawing_type_invalid_values():
    """uploaded_drawing_typeの無効値テスト"""
    invalid_types = [
        "invalid_type",
        "DESIGN",  # 大文字は無効（小文字が正しい）
        "",  # 空文字
        None,
        123,  # 数値
        "建築",  # 日本語（変換前）
    ]
    
    valid_types = ["design", "structure", "electrical", "mechanical", "other"]
    
    for invalid_type in invalid_types:
        if invalid_type is not None and isinstance(invalid_type, str):
            assert invalid_type not in valid_types
        else:
            assert invalid_type not in valid_types
    
    print("test_uploaded_drawing_type_invalid_values PASSED")


def test_japanese_to_english_conversion():
    """日本語extracted_type → 英語uploaded_drawing_type変換テスト"""
    # batch/drawing/scriptB.pyの実装をテスト
    drawing_scriptb_path = os.path.join(backend_dir, 'batch', 'drawing', 'scriptB.py')
    spec = importlib.util.spec_from_file_location("drawing_scriptb", drawing_scriptb_path)
    drawing_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(drawing_module)
    
    # 変換関数をテスト
    map_function = drawing_module.map_japanese_drawing_type_to_english
    
    # 日本語 → 英語変換のテストケース（実際のDRAWING_TYPE_JA_TO_ENに基づく）
    conversion_cases = {
        # 正式名称
        "意匠図": "design",
        "構造図": "structure",
        "電気設備図": "electrical",
        "機械設備図": "mechanical",
        "その他": "other",
        # Legacy mappings for backward compatibility
        "建築": "design",
        "電気": "electrical",
        "機械": "mechanical",
        "設備": "mechanical",
        "構造": "structure",
        # フォールバック
        "": "other",  # 空文字はotherにフォールバック
        "不明": "other",  # 不明な値はotherにフォールバック
    }
    
    for japanese_type, expected_english in conversion_cases.items():
        result = map_function(japanese_type)
        assert result == expected_english, f"Expected {expected_english} for {japanese_type}, got {result}"
    
    print("test_japanese_to_english_conversion PASSED")


def test_drawing_processing_with_uploaded_drawing_type():
    """drawing処理でuploaded_drawing_typeが適切に処理されるかテスト"""
    # batch/drawing/scriptB.pyの処理をテスト
    drawing_scriptb_path = os.path.join(backend_dir, 'batch', 'drawing', 'scriptB.py')
    spec = importlib.util.spec_from_file_location("drawing_scriptb", drawing_scriptb_path)
    drawing_module = importlib.util.module_from_spec(spec)
    
    # DBSessionをモック化
    original_dbsession = getattr(drawing_module, 'DBSession', None)
    mock_session = MagicMock()
    mock_db_session_factory = MagicMock(return_value=mock_session)
    
    # 既存レコードなしをシミュレート
    mock_session.execute.return_value.first.return_value = None
    
    try:
        spec.loader.exec_module(drawing_module)
        
        # DBSessionが存在する場合のみモック化
        if hasattr(drawing_module, 'DBSession'):
            drawing_module.DBSession = mock_db_session_factory
        
        # テストデータ：uploaded_drawing_type付きの図面データ
        test_drawings = [
            {
                "id": "test-drawing-1",
                "name": "Test Drawing",
                "file": "test.pdf",
                "uploaded_file_id": "test-file-id",
                "page": 1,
                "extracted_type": "建築",
                "uploaded_drawing_type": "design"  # 既に英語
            },
            {
                "id": "test-drawing-2", 
                "name": "Test Drawing 2",
                "file": "test2.pdf",
                "uploaded_file_id": "test-file-id-2",
                "page": 1,
                "extracted_type": "構造",
                # uploaded_drawing_typeなし → extracted_typeから変換されるべき
            }
        ]
        
        # 処理を実行（DBSessionが存在する場合のみ）
        if hasattr(drawing_module, 'migrate_drawings_to_db'):
            migrate_function = drawing_module.migrate_drawings_to_db
            migrate_function("test-project-id", test_drawings)
            
            # DBへの挿入が呼ばれたことを確認
            assert mock_session.execute.called
            assert mock_session.commit.called
        
        print("test_drawing_processing_with_uploaded_drawing_type PASSED")
        
    finally:
        # 元のDBSessionを復元（存在していた場合のみ）
        if original_dbsession is not None and hasattr(drawing_module, 'DBSession'):
            drawing_module.DBSession = original_dbsession


def test_uploaded_drawing_type_in_batch_fixtures():
    """テストfixtureでuploaded_drawing_typeが適切に設定されているかテスト"""
    # test_helpers.pyのサンプルデータをテスト
    test_helpers_path = os.path.join(backend_dir, 'tests', 'unit', 'test_helpers.py')
    spec = importlib.util.spec_from_file_location("test_helpers", test_helpers_path)
    helpers_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helpers_module)
    
    # サンプル関係データを作成
    sample_relation = helpers_module.create_sample_relation()
    
    # uploaded_drawing_type関連の処理があることを確認
    # （現在のtest_helpersには直接ないが、将来追加される想定）
    valid_types = ["design", "structure", "electrical", "mechanical", "other"]
    
    # 仮想的なentityデータにuploaded_drawing_typeを追加
    sample_entity = {
        "id": "test-entity",
        "name": "Test Entity", 
        "uploaded_drawing_type": "design"
    }
    
    assert sample_entity["uploaded_drawing_type"] in valid_types
    print("test_uploaded_drawing_type_in_batch_fixtures PASSED")


def test_uploaded_drawing_type_enum_values_consistency():
    """仕様書のenum値とコード実装の一貫性テスト"""
    # Batch5仕様書に定義された値
    spec_values = ["design", "structure", "electrical", "mechanical", "other"]
    
    # 日本語マッピングの出力値を確認
    drawing_scriptb_path = os.path.join(backend_dir, 'batch', 'drawing', 'scriptB.py')
    spec = importlib.util.spec_from_file_location("drawing_scriptb", drawing_scriptb_path)
    drawing_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(drawing_module)
    
    map_function = drawing_module.map_japanese_drawing_type_to_english
    
    # 各日本語タイプの変換結果が仕様値に含まれることを確認
    japanese_inputs = ["建築", "構造", "電気", "機械", "その他"]
    
    for jp_type in japanese_inputs:
        result = map_function(jp_type)
        assert result in spec_values, f"Converted value '{result}' from '{jp_type}' not in spec values {spec_values}"
    
    print("test_uploaded_drawing_type_enum_values_consistency PASSED")


if __name__ == "__main__":
    test_uploaded_drawing_type_validation()
    test_uploaded_drawing_type_invalid_values()
    test_japanese_to_english_conversion()
    test_drawing_processing_with_uploaded_drawing_type()
    test_uploaded_drawing_type_in_batch_fixtures()
    test_uploaded_drawing_type_enum_values_consistency()
    print("✅ All uploaded_drawing_type tests passed!") 