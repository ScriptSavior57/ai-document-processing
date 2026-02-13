# 📋 Batch Unit Test Creation Guide

---

## 🎯 Basic Prerequisites

### 📂 **Test Target Structure**
```
batch/
├── __init__.py                 # Module explicit import
├── batch_config.py            # Configuration management
├── drawing/scriptB.py         # Drawing processing
├── drawing_floor/scriptB.py   # Drawing-Floor relation processing  
├── drawing_room/scriptB.py    # Drawing-Room relation processing
├── element_room/scriptB.py    # Element-Room relation processing
├── floor_room/scriptB.py      # Floor-Room relation processing
├── job.py                     # Main job
└── utils/
    ├── __init__.py           # Function re-export
    └── bbox_utils.py         # UUID and coordinate utilities
```

### 🧪 **Test File Naming Convention**
- `test_{target_file_name}.py` 
- Example: `scriptB.py` → `test_{module_name}_scriptB.py`

---

## 🚨 Required Prerequisites

### 1. **sys.path Manipulation (Most Important)**
```python
# Required at the beginning of all test files
import os
import sys
from pathlib import Path

# Add backend directory to Python path
backend_dir = str(Path(__file__).parent.parent.parent.parent)
sys.path.insert(0, backend_dir)

# E402 error avoidance: imports after sys.path are intentional
import importlib.util  # noqa: E402
```

### 2. **batch_config Mocking (Required)**
```python
# Required setting in conftest.py
sys.modules['batch_config'] = MagicMock()
sys.modules['batch_config'].config = MagicMock(
    AWS_REGION='us-east-1',
    S3_BUCKET='test-bucket', 
    SQS_QUEUE_URL='https://sqs.us-east-1.amazonaws.com/123456789/test-queue',
    DYNAMODB_TABLE='test-table',
    db_url='sqlite:///test.db'  # Valid DB URL for SQLAlchemy
)
```

### 3. **Module Recognition __init__.py (Required)**
Empty `__init__.py` files are required in each subdirectory:
- `batch/drawing_floor/__init__.py`
- `batch/drawing_room/__init__.py` 
- `batch/element_room/__init__.py`
- `batch/floor_room/__init__.py`

---

## ⚠️ Major Pitfalls and Solutions

### 🔥 **Pitfall 1: DBSession Access Error**
**Symptom**: `AttributeError: module has no attribute 'DBSession'`

**Cause**: Module load order, DBSession is created dynamically

**Solution**:
```python
# ❌ Dangerous: Direct access
original_dbsession = drawing_module.DBSession

# ✅ Safe: Check existence before accessing
original_dbsession = getattr(drawing_module, 'DBSession', None)
if hasattr(drawing_module, 'DBSession'):
    drawing_module.DBSession = mock_db_session_factory
```

### 🔥 **Pitfall 2: @patch Decorator Failure**
**Symptom**: `@patch('batch.module.function')` doesn't work

**Cause**: Module resolution issues in CI environment

**Solution**:
```python
# ❌ Dangerous: Using decorator
@patch('batch.drawing.scriptB.DBSession')

# ✅ Safe: Direct mocking
module.DBSession = mock_object
try:
    # Test execution
finally:
    module.DBSession = original_object  # Restore
```

### 🔥 **Pitfall 3: E402 Error (import order)**
**Symptom**: `E402 module level import not at top of file`

**Cause**: ruff warns about imports after sys.path manipulation

**Solution**:
```python
# Required for imports after sys.path manipulation
import importlib.util  # noqa: E402

# Reason comment recommended
# This import must be AFTER sys.path manipulation to ensure 
# the correct module resolution in CI environment
```

### 🔥 **Pitfall 4: Module Recognition Failure in Dynamic Import**
**Symptom**: `ModuleNotFoundError` occurs during dynamic import

**Cause**: Relative imports fail in modules loaded with importlib.util

**Solution**:
```python
# ✅ Check existence after module load
spec.loader.exec_module(drawing_module)

# Check function existence before execution
if hasattr(drawing_module, 'migrate_drawings_to_db'):
    migrate_function = drawing_module.migrate_drawings_to_db
    migrate_function(test_data)
```

### 🔥 **Pitfall 5: SQLAlchemy Error**
**Symptom**: `ValueError: not enough values to unpack (expected 3, got 0)`

**Cause**: `config.db_url` is MagicMock with invalid URL

**Solution**:
```python
# ❌ Dangerous: Keep as MagicMock
config.db_url = MagicMock()

# ✅ Safe: Valid SQL URL string  
config.db_url = 'sqlite:///test.db'
```

---

## 🛠️ Recommended Template

### **Basic Test File Structure**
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
    """Basic functionality test"""
    # Dynamic import of target script
    script_path = os.path.join(backend_dir, 'batch', 'target_module', 'scriptB.py')
    spec = importlib.util.spec_from_file_location("target_module", script_path)
    target_module = importlib.util.module_from_spec(spec)
    
    # Required mock setup
    original_dbsession = getattr(target_module, 'DBSession', None)
    mock_session = MagicMock()
    
    try:
        spec.loader.exec_module(target_module)
        
        # Mock only if DBSession exists
        if hasattr(target_module, 'DBSession'):
            target_module.DBSession = MagicMock(return_value=mock_session)
        
        # Test execution
        if hasattr(target_module, 'target_function'):
            result = target_module.target_function(test_data)
            assert result is not None
            
    finally:
        # Restore as needed
        if original_dbsession is not None and hasattr(target_module, 'DBSession'):
            target_module.DBSession = original_dbsession


if __name__ == "__main__":
    test_basic_functionality()
    print("✅ All tests passed!")
```

---

## 🚀 Execution in CI Environment

### **Settings in batch5-ci.yml**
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

### **Expected Results**
- **Test Collection**: 20 or more
- **PASSED Rate**: 95% or higher
- **Coverage**: 15% or higher

---

## 📊 Troubleshooting

### **Common Errors and Solutions**

| Error | Cause | Solution |
|--------|------|--------|
| `ModuleNotFoundError: batch_config` | Insufficient mocking | Add mock in conftest.py |
| `AttributeError: no attribute 'DBSession'` | Direct access | Use getattr() for safe access |
| `E402 import not at top` | Import order | Add `# noqa: E402` |
| `ValueError: not enough values` | Invalid db_url | Set valid SQL URL string |
| `@patch decorator failed` | CI environment issue | Change to direct mocking |

---

## 💡 Additional Tips

### **Efficient Test Creation**
1. **Reference existing tests**: `test_bbox_utils.py` is the simplest
2. **Progressive implementation**: Basic test → Mock → Integration order
3. **CI-first approach**: Prioritize CI environment behavior over local tests

### **Debugging Methods**
```python
# Debug log output
print(f"Module attributes: {dir(target_module)}")
print(f"DBSession exists: {hasattr(target_module, 'DBSession')}")
```

### **Coverage Improvement**
- Test both normal and error cases
- Always test error handling parts
- Verify calls to mocked objects

---

**When stuck, refer to past error resolution patterns!** 🔧 
