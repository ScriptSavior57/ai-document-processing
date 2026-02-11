"""
Utility functions for batch scripts
"""

import uuid

# Global namespace for consistent UUID generation
NAMESPACE_UUID = uuid.UUID('6ba7b810-9dad-11d1-80b4-00c04fd430c8')  # Using namespace_dns

def generate_deterministic_uuid(project_id: str, entity_id: str) -> str:
    """
    Generate a deterministic UUID from a project ID and entity ID.

    Args:
        project_id: The project ID
        entity_id: The entity ID (e.g., 'D001', 'F001')

    Returns:
        A deterministic UUID as a string
    """
    # Consistent format for name generation
    name = f"{project_id}:{entity_id}"

    # Use uuid5 with the fixed namespace
    return str(uuid.uuid5(NAMESPACE_UUID, name))
