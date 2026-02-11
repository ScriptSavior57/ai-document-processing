from app.db.models.file import File

files: list[File] = [
    {
        "id": "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa",
        "file_name": "Example File 1.pdf",
        "file_path": "/uploads/example/file1.pdf",
        "content_type": "application/pdf",
        "type": "design",
        "building_id": "80bf26d9-5d59-4abc-b31d-48abea020393",
        "created_at": "2024-01-01 00:00:00",
        "updated_at": "2024-01-01 00:00:00",
        "deleted_at": None,
    },
    {
        "id": "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb",
        "file_name": "Example File 2.pdf",
        "file_path": "/uploads/example/file2.pdf",
        "content_type": "application/pdf",
        "type": "structure",
        "building_id": "80bf26d9-5d59-4abc-b31d-48abea020393",
        "created_at": "2024-01-01 00:00:00",
        "updated_at": "2024-01-01 00:00:00",
        "deleted_at": None,
    },
]

