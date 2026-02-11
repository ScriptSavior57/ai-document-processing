"""
Utils module for batch processing
Re-exports functions from the main utils.py file
"""
import os
import sys

# Add parent directory to path to import from utils.py
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

try:
    from utils import generate_deterministic_uuid
    __all__ = ['generate_deterministic_uuid']
except ImportError:
    # Fallback: import directly from the utils.py file
    import importlib.util
    utils_path = os.path.join(os.path.dirname(__file__), '..', 'utils.py')
    spec = importlib.util.spec_from_file_location("utils_module", utils_path)
    utils_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(utils_module)
    generate_deterministic_uuid = utils_module.generate_deterministic_uuid
    __all__ = ['generate_deterministic_uuid']
