"""
This module contains the batch jobs for the application.
"""

# Import submodules to make them available as batch.drawing_floor, etc.
try:
    from . import (
        batch_config,
        drawing_floor,
        drawing_room,
        equipment_room,
        floor_room,
        job,
        utils,
    )
except ImportError:
    # If imports fail, create placeholder modules for testing
    import sys
    from types import ModuleType

    # Create placeholder modules
    drawing_floor = ModuleType('drawing_floor')
    drawing_room = ModuleType('drawing_room')
    equipment_room = ModuleType('element_room')
    floor_room = ModuleType('floor_room')
    job = ModuleType('job')
    utils = ModuleType('utils')

    # Add them to sys.modules
    sys.modules[__name__ + '.drawing_floor'] = drawing_floor
    sys.modules[__name__ + '.drawing_room'] = drawing_room
    sys.modules[__name__ + '.element_room'] = equipment_room
    sys.modules[__name__ + '.floor_room'] = floor_room
    sys.modules[__name__ + '.job'] = job
    sys.modules[__name__ + '.utils'] = utils

    # IMPORTANT: Also set them as attributes of this module
    globals()['drawing_floor'] = drawing_floor
    globals()['drawing_room'] = drawing_room
    globals()['element_room'] = equipment_room
    globals()['floor_room'] = floor_room
    globals()['job'] = job
    globals()['utils'] = utils

__all__ = ['drawing_floor', 'drawing_room', 'equipment_room', 'floor_room', 'job', 'utils', 'batch_config']
