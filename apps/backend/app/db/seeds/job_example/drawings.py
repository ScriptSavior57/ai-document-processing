from app.db.models.drawing import Drawing

drawings: list[Drawing] = [
    {
        "id": "44444444-4444-4444-4444-444444444444",
        "name": "Drawing 1",
        "file": "example1.pdf",
        "uploaded_file_id": "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa",
        "page": 1,
        "extracted_type": "LAYOUT",
        "uploaded_drawing_type": "design",
        "job_id": "11111111-1111-1111-1111-111111111111",
        "created_at": "2024-01-01 00:00:00",
        "updated_at": "2024-01-01 00:00:00",
        "deleted_at": None,
    },
    {
        "id": "44444444-4444-4444-4444-444444444445",
        "name": "Drawing 2",
        "file": "example2.pdf",
        "uploaded_file_id": "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb",
        "page": 1,
        "extracted_type": "WIRING",
        "uploaded_drawing_type": "structure",
        "job_id": "11111111-1111-1111-1111-111111111111",
        "created_at": "2024-01-01 00:00:00",
        "updated_at": "2024-01-01 00:00:00",
        "deleted_at": None,
    },
]

