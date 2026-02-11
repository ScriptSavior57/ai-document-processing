from enum import Enum


class DrawingTypeEnum(str, Enum):
    """Drawing Types Enum"""
    design = "design"
    structure = "structure"
    electrical = "electrical"
    mechanical = "mechanical"
    other = "other"

class UserRole(str, Enum):
    """User role enum"""
    ADMINISTRATOR = "ADMINISTRATOR"
    MANAGER = "MANAGER"
    EDITOR = "EDITOR"

class JobUserType(str, Enum):
    """Job-User relation type enum"""
    PJC = "PJC"
    JOB_PJC = "JOB_PJC"
    STAFF = "STAFF"

class JobStatus(str, Enum):
    """Job status enum"""
    NEW = "new"
    WIP = "wip"
    DONE = "done"
