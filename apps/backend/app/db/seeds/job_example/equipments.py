from app.db.models.equipment import Equipment

equipments: list[Equipment] = [
    {
        "id": "33333333-3333-3333-3333-333333333334",
        "name": "Equipment 1",
        "status": "Available",
        "code": "EQ001",
        "extracted_type": "equipment",
        "uploaded_drawing_type": "design",
        "file_id": "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa",
        "job_id": "11111111-1111-1111-1111-111111111111",
        "generation_id": "cccccccc-cccc-cccc-cccc-cccccccccccc",
        "table_figure_id": "22222222-2222-2222-2222-222222222223",
        "room_id": "11111111-1111-1111-1111-111111111112",
        "created_at": "2024-01-01 00:00:00",
        "updated_at": "2024-01-01 00:00:00",
        "deleted_at": None,
    },
    {
        "id": "33333333-3333-3333-3333-333333333335",
        "name": "Equipment 2",
        "status": "In Use",
        "code": "EQ002",
        "extracted_type": "equipment",
        "uploaded_drawing_type": "structure",
        "file_id": "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb",
        "job_id": "11111111-1111-1111-1111-111111111111",
        "generation_id": "dddddddd-dddd-dddd-dddd-dddddddddddd",
        "table_figure_id": "22222222-2222-2222-2222-222222222224",
        "room_id": "11111111-1111-1111-1111-111111111113",
        "created_at": "2024-01-01 00:00:00",
        "updated_at": "2024-01-01 00:00:00",
        "deleted_at": None,
    },
]

