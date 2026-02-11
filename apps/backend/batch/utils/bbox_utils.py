
import uuid


def generate_deterministic_uuid(project_id: str, entity_id: str) -> str:
    """Generates a deterministic UUID based on project_id and entity_id."""
    namespace = uuid.UUID('6ba7b810-9dad-11d1-80b4-00c04fd430c8') # DNS namespace
    return str(uuid.uuid5(namespace, f"{project_id}-{entity_id}"))
