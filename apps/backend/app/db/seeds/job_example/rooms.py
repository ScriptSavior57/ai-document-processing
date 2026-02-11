from app.db.models.room import Room

rooms: list[Room] = [
    {
        "id": "11111111-1111-1111-1111-111111111112",
        "name": "Room 1",
        "uploaded_drawing_type": "design",
        "file_id": "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa",
        "job_id": "11111111-1111-1111-1111-111111111111",
        "generation_id": "cccccccc-cccc-cccc-cccc-cccccccccccc",
        "floor_id": "eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee",
        "created_at": "2024-01-01 00:00:00",
        "updated_at": "2024-01-01 00:00:00",
        "deleted_at": None,
    },
    {
        "id": "11111111-1111-1111-1111-111111111113",
        "name": "Room 2",
        "uploaded_drawing_type": "structure",
        "file_id": "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb",
        "job_id": "11111111-1111-1111-1111-111111111111",
        "generation_id": "cccccccc-cccc-cccc-cccc-cccccccccccc",
        "floor_id": "ffffffff-ffff-ffff-ffff-ffffffffffff",
        "created_at": "2024-01-01 00:00:00",
        "updated_at": "2024-01-01 00:00:00",
        "deleted_at": None,
    },
]

