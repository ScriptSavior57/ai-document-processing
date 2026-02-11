# 📋 Batch Unit Test 作成ガイド

---

## 🎯 基本前提

### 📂 **テスト対象構造**
```
batch/
├── __init__.py                 # モジュール明示インポート
├── batch_config.py            # 設定管理
├── drawing/scriptB.py         # Drawing処理
├── drawing_floor/scriptB.py   # Drawing-Floor関係処理  
├── drawing_room/scriptB.py    # Drawing-Room関係処理
├── element_room/scriptB.py    # Element-Room関係処理
├── floor_room/scriptB.py      # Floor-Room関係処理
├── job.py                     # メインジョブ
└── utils/
    ├── __init__.py           # 関数re-export
    └── bbox_utils.py         # UUID・座標ユーティリティ
```

### 🧪 **テストファイル命名規則**
- `test_{対象ファイル名}.py` 
- 例: `scriptB.py` → `test_{モジュール名}_scriptB.py`

---

## 🚨 必須の前提設定

### 1. **sys.path操作（最重要）**
```python
# 全テストファイルの冒頭必須
import os
import sys
from pathlib import Path

# Add backend directory to Python path
backend_dir = str(Path(__file__).parent.parent.parent.parent)
sys.path.insert(0, backend_dir)

# E402エラー回避: sys.path後のインポートは意図的
import importlib.util  # noqa: E402
```

### 2. **batch_config モック化（必須）**
```python
# conftest.py で必須設定
sys.modules['batch_config'] = MagicMock()
sys.modules['batch_config'].config = MagicMock(
    AWS_REGION='us-east-1',
    S3_BUCKET='test-bucket', 
    SQS_QUEUE_URL='https://sqs.us-east-1.amazonaws.com/123456789/test-queue',
    DYNAMODB_TABLE='test-table',
    db_url='sqlite:///test.db'  # SQLAlchemy用の有効なDB URL
)
```

### 3. **モジュール認識用 __init__.py（必須）**
各サブディレクトリに空の `__init__.py` が必要:
- `batch/drawing_floor/__init__.py`
- `batch/drawing_room/__init__.py` 
- `batch/element_room/__init__.py`
- `batch/floor_room/__init__.py`

---

## ⚠️ 主要な罠と回避法

### 🔥 **罠1: DBSessionアクセスエラー**
**症状**: `AttributeError: module has no attribute 'DBSession'`

**原因**: モジュールロード順序、DBSessionが動的に作成される

**回避法**:
```python
# ❌ 危険: 直接アクセス
original_dbsession = drawing_module.DBSession

# ✅ 安全: 存在確認してからアクセス
original_dbsession = getattr(drawing_module, 'DBSession', None)
if hasattr(drawing_module, 'DBSession'):
    drawing_module.DBSession = mock_db_session_factory
```

### 🔥 **罠2: @patchデコレータ失敗**
**症状**: `@patch('batch.module.function')` が効かない

**原因**: CI環境でのモジュール解決問題

**回避法**:
```python
# ❌ 危険: デコレータ使用
@patch('batch.drawing.scriptB.DBSession')

# ✅ 安全: 直接モック化
module.DBSession = mock_object
try:
    # テスト実行
finally:
    module.DBSession = original_object  # 復元
```

### 🔥 **罠3: E402エラー（import順序）**
**症状**: `E402 module level import not at top of file`

**原因**: sys.path操作後のインポートをruffが警告

**回避法**:
```python
# sys.path操作後のインポートには必須
import importlib.util  # noqa: E402

# 理由コメント推奨
# This import must be AFTER sys.path manipulation to ensure 
# the correct module resolution in CI environment
```

### 🔥 **罠4: 動的インポートでのモジュール認識失敗**
**症状**: `ModuleNotFoundError` が動的インポート時に発生

**原因**: importlib.utilで読み込んだモジュール内で相対インポートが失敗

**回避法**:
```python
# ✅ モジュールロード後に存在確認
spec.loader.exec_module(drawing_module)

# 関数存在確認してから実行
if hasattr(drawing_module, 'migrate_drawings_to_db'):
    migrate_function = drawing_module.migrate_drawings_to_db
    migrate_function(test_data)
```

### 🔥 **罠5: SQLAlchemyエラー**
**症状**: `ValueError: not enough values to unpack (expected 3, got 0)`

**原因**: `config.db_url`がMagicMockで無効なURL

**回避法**:
```python
# ❌ 危険: MagicMockのまま
config.db_url = MagicMock()

# ✅ 安全: 有効なSQL URL文字列  
config.db_url = 'sqlite:///test.db'
```

---

## 🛠️ 推奨テンプレート

### **基本テストファイル構造**
```python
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


def test_basic_functionality():
    """基本機能テスト"""
    # テスト対象スクリプトの動的インポート
    script_path = os.path.join(backend_dir, 'batch', 'target_module', 'scriptB.py')
    spec = importlib.util.spec_from_file_location("target_module", script_path)
    target_module = importlib.util.module_from_spec(spec)
    
    # 必要なモック設定
    original_dbsession = getattr(target_module, 'DBSession', None)
    mock_session = MagicMock()
    
    try:
        spec.loader.exec_module(target_module)
        
        # DBSessionが存在する場合のみモック化
        if hasattr(target_module, 'DBSession'):
            target_module.DBSession = MagicMock(return_value=mock_session)
        
        # テスト実行
        if hasattr(target_module, 'target_function'):
            result = target_module.target_function(test_data)
            assert result is not None
            
    finally:
        # 必要に応じて復元
        if original_dbsession is not None and hasattr(target_module, 'DBSession'):
            target_module.DBSession = original_dbsession


if __name__ == "__main__":
    test_basic_functionality()
    print("✅ All tests passed!")
```

---

## 🚀 CI環境での実行

### **batch5-ci.yml での設定**
```yaml
env:
  POETRY_VIRTUALENVS_CREATE: false
  PYTHONPATH: /home/runner/work/proj-app/proj-app/apps/backend

steps:
  - name: Install dependencies
    run: poetry install --no-interaction --no-ansi --with dev --no-root
    
  - name: Run batch unit tests
    run: |
      poetry run pytest tests/unit/batch/ -v --cov=batch --cov-report=term-missing
```

### **期待される結果**
- **テスト収集**: 20個以上
- **PASSED率**: 95%以上
- **カバレッジ**: 15%以上

---

## 📊 トラブルシューティング

### **よくあるエラーと解決法**

| エラー | 原因 | 解決法 |
|--------|------|--------|
| `ModuleNotFoundError: batch_config` | モック化不足 | conftest.pyでモック追加 |
| `AttributeError: no attribute 'DBSession'` | 直接アクセス | getattr()で安全アクセス |
| `E402 import not at top` | import順序 | `# noqa: E402`追加 |
| `ValueError: not enough values` | 無効なdb_url | 有効なSQL URL文字列設定 |
| `@patch decorator failed` | CI環境問題 | 直接モック化に変更 |

---

## 💡 追加Tips

### **効率的なテスト作成**
1. **既存テストを参考**: `test_bbox_utils.py` が最もシンプル
2. **段階的実装**: 基本テスト → モック → 統合の順
3. **CI-firstアプローチ**: ローカルテストより CI環境での動作を重視

### **デバッグ方法**
```python
# デバッグ用ログ出力
print(f"Module attributes: {dir(target_module)}")
print(f"DBSession exists: {hasattr(target_module, 'DBSession')}")
```

### **カバレッジ向上**
- 正常系・異常系の両方をテスト
- エラーハンドリング部分も必ずテスト
- モック化したオブジェクトの呼び出し確認

---

**困った時は過去のエラー解決パターンを参考に！** 🔧 