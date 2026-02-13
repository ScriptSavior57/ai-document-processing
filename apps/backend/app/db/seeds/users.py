from datetime import datetime

from app.shared.types.enums import UserRole

from ._lib import pw

users = [
    {
        "id": "50b3d901-9fe9-4b3a-8d0e-e0994558cf02",
        "email_address": "admin@test.jp",
        "password": pw,
        "first_name": "Test",
        "last_name": "Administrator",
        "role": UserRole.ADMINISTRATOR.value,
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
    },
    {
        "id": "4e097373-163f-4093-be4d-80b0e4c528a0",
        "email_address": "manager@test.jp",
        "password": pw,
        "first_name": "Test",
        "last_name": "Manager",
        "role": UserRole.MANAGER.value,
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
    },
    {
        "id": "5430eed3-7bb5-438e-80f9-3c088a918c5c",
        "email_address": "editor@test.jp",
        "password": pw,
        "first_name": "Test",
        "last_name": "Editor",
        "role": UserRole.EDITOR.value,
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
    },
]
