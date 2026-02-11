import json

from sqlalchemy import text

from app.db.seeds.job_example.buildings_to_jobs import buildings_to_jobs
from app.db.seeds.job_example.drawing_equipment_relations import (
    drawing_equipment_relations,
)
from app.db.seeds.job_example.drawing_figure_relations import drawing_figure_relations
from app.db.seeds.job_example.drawing_floor_relations import drawing_floor_relations
from app.db.seeds.job_example.drawing_room_relations import drawing_room_relations
from app.db.seeds.job_example.drawings import drawings
from app.db.seeds.job_example.equipment_figure_relations import (
    equipment_figure_relations,
)
from app.db.seeds.job_example.equipment_room_relations import equipment_room_relations
from app.db.seeds.job_example.equipments import equipments
from app.db.seeds.job_example.files import files
from app.db.seeds.job_example.floor_room_relations import floor_room_relations
from app.db.seeds.job_example.floors import floors
from app.db.seeds.job_example.folder import folder
from app.db.seeds.job_example.generations import generations
from app.db.seeds.job_example.job import job
from app.db.seeds.job_example.notifications import notifications
from app.db.seeds.job_example.rooms import rooms
from app.db.seeds.job_example.table_figures import figures as table_figures
from app.db.seeds.job_example.users_to_jobs import users_to_jobs


def run_seed(conn):
    # Insert Folder
    print("Seeding folder...")
    conn.execute(
        text(
            """
            INSERT INTO folders (id, name, created_at, updated_at, deleted_at)
            VALUES (:id, :name, :created_at, :updated_at, :deleted_at)
            ON DUPLICATE KEY UPDATE
                name = VALUES(name),
                created_at = VALUES(created_at),
                updated_at = VALUES(updated_at),
                deleted_at = VALUES(deleted_at);
            """
        ),
        {
            "id": folder["id"],
            "name": folder["name"],
            "created_at": folder["created_at"],
            "updated_at": folder["updated_at"],
            "deleted_at": folder["deleted_at"],
        },
    )
    print("Folder seeded successfully!")

    # Insert Job
    print("Seeding job...")
    conn.execute(
        text(
            """
            INSERT INTO jobs (id, name, summary, description, status, year_built, jvm_client_code, client_name, job_code, created_at, updated_at, deleted_at)
            VALUES (:id, :name, :summary, :description, :status, :year_built, :jvm_client_code, :client_name, :job_code, :created_at, :updated_at, :deleted_at)
            ON DUPLICATE KEY UPDATE
                name = VALUES(name),
                summary = VALUES(summary),
                description = VALUES(description),
                status = VALUES(status),
                year_built = VALUES(year_built),
                jvm_client_code = VALUES(jvm_client_code),
                client_name = VALUES(client_name),
                job_code = VALUES(job_code),
                created_at = VALUES(created_at),
                updated_at = VALUES(updated_at),
                deleted_at = VALUES(deleted_at);
            """
        ),
        {
            "id": job["id"],
            "name": job["name"],
            "summary": job["summary"],
            "description": job.get("description"),
            "status": job["status"],
            "year_built": job["year_built"],
            "jvm_client_code": job["jvm_client_code"],
            "client_name": job["client_name"],
            "job_code": job["job_code"],
            "created_at": job["created_at"],
            "updated_at": job["updated_at"],
            "deleted_at": job["deleted_at"],
        },
    )
    print("Job seeded successfully!")

    # Insert Generations
    print("Seeding generations...")
    for generation in generations:
        conn.execute(
            text(
                """
                INSERT INTO generations (id, job_id, launched_at, batch_1_status, batch_1_updated_at, batch_2_status, batch_2_updated_at, batch_3_status, batch_3_updated_at, batch_4_status, batch_4_updated_at, batch_5_status, batch_5_updated_at, created_at, updated_at, deleted_at)
                VALUES (:id, :job_id, :launched_at, :batch_1_status, :batch_1_updated_at, :batch_2_status, :batch_2_updated_at, :batch_3_status, :batch_3_updated_at, :batch_4_status, :batch_4_updated_at, :batch_5_status, :batch_5_updated_at, :created_at, :updated_at, :deleted_at)
                ON DUPLICATE KEY UPDATE
                    job_id = VALUES(job_id),
                    launched_at = VALUES(launched_at),
                    batch_1_status = VALUES(batch_1_status),
                    batch_1_updated_at = VALUES(batch_1_updated_at),
                    batch_2_status = VALUES(batch_2_status),
                    batch_2_updated_at = VALUES(batch_2_updated_at),
                    batch_3_status = VALUES(batch_3_status),
                    batch_3_updated_at = VALUES(batch_3_updated_at),
                    batch_4_status = VALUES(batch_4_status),
                    batch_4_updated_at = VALUES(batch_4_updated_at),
                    batch_5_status = VALUES(batch_5_status),
                    batch_5_updated_at = VALUES(batch_5_updated_at),
                    created_at = VALUES(created_at),
                    updated_at = VALUES(updated_at),
                    deleted_at = VALUES(deleted_at);
                """
            ),
            {
                "id": generation["id"],
                "job_id": generation["job_id"],
                "launched_at": generation.get("launched_at"),
                "batch_1_status": generation["batch_1_status"],
                "batch_1_updated_at": generation.get("batch_1_updated_at"),
                "batch_2_status": generation["batch_2_status"],
                "batch_2_updated_at": generation.get("batch_2_updated_at"),
                "batch_3_status": generation["batch_3_status"],
                "batch_3_updated_at": generation.get("batch_3_updated_at"),
                "batch_4_status": generation["batch_4_status"],
                "batch_4_updated_at": generation.get("batch_4_updated_at"),
                "batch_5_status": generation["batch_5_status"],
                "batch_5_updated_at": generation.get("batch_5_updated_at"),
                "created_at": generation["created_at"],
                "updated_at": generation["updated_at"],
                "deleted_at": generation["deleted_at"],
            },
        )
    print("Generations seeded successfully!")

    # Insert Files
    print("Seeding files...")
    for file in files:
        conn.execute(
            text(
                """
                INSERT INTO files (id, file_name, file_path, content_type, type, building_id, created_at, updated_at, deleted_at)
                VALUES (:id, :file_name, :file_path, :content_type, :type, :building_id, :created_at, :updated_at, :deleted_at)
                ON DUPLICATE KEY UPDATE
                    file_name = VALUES(file_name),
                    file_path = VALUES(file_path),
                    content_type = VALUES(content_type),
                    type = VALUES(type),
                    building_id = VALUES(building_id),
                    created_at = VALUES(created_at),
                    updated_at = VALUES(updated_at),
                    deleted_at = VALUES(deleted_at);
                """
            ),
            {
                "id": file["id"],
                "file_name": file["file_name"],
                "file_path": file["file_path"],
                "content_type": file["content_type"],
                "type": file["type"],
                "building_id": file["building_id"],
                "created_at": file["created_at"],
                "updated_at": file["updated_at"],
                "deleted_at": file["deleted_at"],
            },
        )
    print(f"Files seeded successfully! ({len(files)} files)")

    # Get all valid file IDs from seed files
    valid_file_ids = {file["id"] for file in files}
    print(f"Found {len(valid_file_ids)} valid file IDs in seed files")

    # Insert TableFigures
    print("Seeding table_figures...")
    for table_figure in table_figures:
        conn.execute(
            text(
                """
                INSERT INTO table_figures (id, name, extracted_type, uploaded_drawing_type, columns, column_with_code, records, job_id, created_at, updated_at, deleted_at)
                VALUES (:id, :name, :extracted_type, :uploaded_drawing_type, :columns, :column_with_code, :records, :job_id, :created_at, :updated_at, :deleted_at)
                ON DUPLICATE KEY UPDATE
                    name = VALUES(name),
                    extracted_type = VALUES(extracted_type),
                    uploaded_drawing_type = VALUES(uploaded_drawing_type),
                    columns = VALUES(columns),
                    column_with_code = VALUES(column_with_code),
                    records = VALUES(records),
                    job_id = VALUES(job_id),
                    created_at = VALUES(created_at),
                    updated_at = VALUES(updated_at),
                    deleted_at = VALUES(deleted_at);
                """
            ),
            {
                "id": table_figure["id"],
                "name": table_figure["name"],
                "extracted_type": table_figure["extracted_type"],
                "uploaded_drawing_type": table_figure["uploaded_drawing_type"],
                "columns": json.dumps(table_figure["columns"]) if table_figure.get("columns") else None,
                "column_with_code": table_figure.get("column_with_code"),
                "records": json.dumps(table_figure["records"]) if table_figure.get("records") else None,
                "job_id": table_figure["job_id"],
                "created_at": table_figure["created_at"],
                "updated_at": table_figure["updated_at"],
                "deleted_at": table_figure["deleted_at"],
            },
        )
    print(f"TableFigures seeded successfully! ({len(table_figures)} table_figures)")

    # Insert Floors
    print("Seeding floors...")
    for floor in floors:
        conn.execute(
            text(
                """
                INSERT INTO floors (id, name, job_id, uploaded_drawing_type, created_at, updated_at, deleted_at)
                VALUES (:id, :name, :job_id, :uploaded_drawing_type, :created_at, :updated_at, :deleted_at)
                ON DUPLICATE KEY UPDATE
                    name = VALUES(name),
                    job_id = VALUES(job_id),
                    uploaded_drawing_type = VALUES(uploaded_drawing_type),
                    created_at = VALUES(created_at),
                    updated_at = VALUES(updated_at),
                    deleted_at = VALUES(deleted_at);
                """
            ),
            {
                "id": floor["id"],
                "name": floor["name"],
                "job_id": floor["job_id"],
                "uploaded_drawing_type": floor.get("uploaded_drawing_type"),
                "created_at": floor["created_at"],
                "updated_at": floor["updated_at"],
                "deleted_at": floor["deleted_at"],
            },
        )
    print(f"Floors seeded successfully! ({len(floors)} floors)")

    # Insert Rooms
    print("Seeding rooms...")
    for room in rooms:
        # Validate file_id - use None if not found in valid file IDs
        file_id = room.get("file_id")
        if file_id and file_id not in valid_file_ids:
            print(f"Warning: file_id {file_id} for room {room['id']} not found in files table, using None")
            file_id = None

        conn.execute(
            text(
                """
                INSERT INTO rooms (id, name, uploaded_drawing_type, file_id, job_id, generation_id, floor_id, created_at, updated_at, deleted_at)
                VALUES (:id, :name, :uploaded_drawing_type, :file_id, :job_id, :generation_id, :floor_id, :created_at, :updated_at, :deleted_at)
                ON DUPLICATE KEY UPDATE
                    name = VALUES(name),
                    uploaded_drawing_type = VALUES(uploaded_drawing_type),
                    file_id = VALUES(file_id),
                    job_id = VALUES(job_id),
                    generation_id = VALUES(generation_id),
                    floor_id = VALUES(floor_id),
                    created_at = VALUES(created_at),
                    updated_at = VALUES(updated_at),
                    deleted_at = VALUES(deleted_at);
                """
            ),
            {
                "id": room["id"],
                "name": room["name"],
                "uploaded_drawing_type": room.get("uploaded_drawing_type"),
                "file_id": file_id,
                "job_id": room["job_id"],
                "generation_id": room.get("generation_id"),
                "floor_id": room.get("floor_id"),
                "created_at": room["created_at"],
                "updated_at": room["updated_at"],
                "deleted_at": room["deleted_at"],
            },
        )
    print(f"Rooms seeded successfully! ({len(rooms)} rooms)")

    # Insert Drawings
    print("Seeding drawings...")
    for drawing in drawings:
        # Validate uploaded_file_id - use None if not found in valid file IDs
        uploaded_file_id = drawing.get("uploaded_file_id")
        if uploaded_file_id and uploaded_file_id not in valid_file_ids:
            print(f"Warning: uploaded_file_id {uploaded_file_id} for drawing {drawing['id']} not found in files table, using None")
            uploaded_file_id = None

        conn.execute(
            text(
                """
                INSERT INTO drawings (id, name, file, uploaded_file_id, page, extracted_type, uploaded_drawing_type, job_id, created_at, updated_at, deleted_at)
                VALUES (:id, :name, :file, :uploaded_file_id, :page, :extracted_type, :uploaded_drawing_type, :job_id, :created_at, :updated_at, :deleted_at)
                ON DUPLICATE KEY UPDATE
                    name = VALUES(name),
                    file = VALUES(file),
                    uploaded_file_id = VALUES(uploaded_file_id),
                    page = VALUES(page),
                    extracted_type = VALUES(extracted_type),
                    uploaded_drawing_type = VALUES(uploaded_drawing_type),
                    job_id = VALUES(job_id),
                    created_at = VALUES(created_at),
                    updated_at = VALUES(updated_at),
                    deleted_at = VALUES(deleted_at);
                """
            ),
            {
                "id": drawing["id"],
                "name": drawing["name"],
                "file": drawing.get("file"),
                "uploaded_file_id": uploaded_file_id,
                "page": drawing.get("page"),
                "extracted_type": drawing.get("extracted_type"),
                "uploaded_drawing_type": drawing.get("uploaded_drawing_type"),
                "job_id": drawing["job_id"],
                "created_at": drawing["created_at"],
                "updated_at": drawing["updated_at"],
                "deleted_at": drawing["deleted_at"],
            },
        )
    print(f"Drawings seeded successfully! ({len(drawings)} drawings)")

    # Insert Equipments
    print("Seeding equipments...")
    for equipment in equipments:
        # Validate file_id - use None if not found in valid file IDs
        file_id = equipment.get("file_id")
        if file_id and file_id not in valid_file_ids:
            print(f"Warning: file_id {file_id} for equipment {equipment['id']} not found in files table, using None")
            file_id = None

        conn.execute(
            text(
                """
                INSERT INTO equipments (id, name, status, code, extracted_type, uploaded_drawing_type, file_id, job_id, generation_id, table_figure_id, room_id, created_at, updated_at, deleted_at)
                VALUES (:id, :name, :status, :code, :extracted_type, :uploaded_drawing_type, :file_id, :job_id, :generation_id, :table_figure_id, :room_id, :created_at, :updated_at, :deleted_at)
                ON DUPLICATE KEY UPDATE
                    name = VALUES(name),
                    status = VALUES(status),
                    code = VALUES(code),
                    extracted_type = VALUES(extracted_type),
                    uploaded_drawing_type = VALUES(uploaded_drawing_type),
                    file_id = VALUES(file_id),
                    job_id = VALUES(job_id),
                    generation_id = VALUES(generation_id),
                    table_figure_id = VALUES(table_figure_id),
                    room_id = VALUES(room_id),
                    created_at = VALUES(created_at),
                    updated_at = VALUES(updated_at),
                    deleted_at = VALUES(deleted_at);
                """
            ),
            {
                "id": equipment["id"],
                "name": equipment["name"],
                "status": equipment.get("status"),
                "code": equipment.get("code"),
                "extracted_type": equipment.get("extracted_type"),
                "uploaded_drawing_type": equipment.get("uploaded_drawing_type"),
                "file_id": file_id,
                "job_id": equipment["job_id"],
                "generation_id": equipment.get("generation_id"),
                "table_figure_id": equipment.get("table_figure_id"),
                "room_id": equipment.get("room_id"),
                "created_at": equipment["created_at"],
                "updated_at": equipment["updated_at"],
                "deleted_at": equipment["deleted_at"],
            },
        )
    print(f"Equipments seeded successfully! ({len(equipments)} equipments)")

    # Insert Building-Job Relations
    print("Seeding building-job relations...")
    for relation in buildings_to_jobs:
        conn.execute(
            text(
                """
                INSERT INTO building_job_relation (id, building_id, job_id)
                VALUES (:id, :building_id, :job_id)
                ON DUPLICATE KEY UPDATE
                    building_id = VALUES(building_id),
                    job_id = VALUES(job_id);
                """
            ),
            {
                "id": relation["id"],
                "building_id": relation["building_id"],
                "job_id": relation["job_id"],
            },
        )
    print("Building-job relations seeded successfully!")

    # Insert User-Job Relations
    print("Seeding user-job relations...")
    for relation in users_to_jobs:
        conn.execute(
            text(
                """
                INSERT INTO job_user_relation (id, user_id, job_id, type)
                VALUES (:id, :user_id, :job_id, :type)
                ON DUPLICATE KEY UPDATE
                    user_id = VALUES(user_id),
                    job_id = VALUES(job_id),
                    type = VALUES(type);
                """
            ),
            {
                "id": relation["id"],
                "user_id": relation["user_id"],
                "job_id": relation["job_id"],
                "type": relation["type"],
            },
        )
    print("User-job relations seeded successfully!")

    # Insert Drawing-Equipment Relations
    print("Seeding drawing-equipment relations...")
    for relation in drawing_equipment_relations:
        conn.execute(
            text(
                """
                INSERT INTO drawing_equipment_relation (id, drawing_id, equipment_id, background_image_size, background_image_path, points_pt)
                VALUES (:id, :drawing_id, :equipment_id, :background_image_size, :background_image_path, :points_pt)
                ON DUPLICATE KEY UPDATE
                    drawing_id = VALUES(drawing_id),
                    equipment_id = VALUES(equipment_id),
                    background_image_size = VALUES(background_image_size),
                    background_image_path = VALUES(background_image_path),
                    points_pt = VALUES(points_pt);
                """
            ),
            {
                "id": relation["id"],
                "drawing_id": relation["drawing_id"],
                "equipment_id": relation["equipment_id"],
                "background_image_size": json.dumps(relation.get("background_image_size")) if relation.get("background_image_size") else None,
                "background_image_path": relation.get("background_image_path"),
                "points_pt": json.dumps(relation.get("points_pt")) if relation.get("points_pt") else None,
            },
        )
    print(f"Drawing-equipment relations seeded successfully! ({len(drawing_equipment_relations)} relations)")

    # Insert Drawing-Figure Relations
    print("Seeding drawing-figure relations...")
    for relation in drawing_figure_relations:
        conn.execute(
            text(
                """
                INSERT INTO drawing_figure_relation (id, drawing_id, table_figure_id, background_image_size, background_image_path, points_pt)
                VALUES (:id, :drawing_id, :table_figure_id, :background_image_size, :background_image_path, :points_pt)
                ON DUPLICATE KEY UPDATE
                    drawing_id = VALUES(drawing_id),
                    table_figure_id = VALUES(table_figure_id),
                    background_image_size = VALUES(background_image_size),
                    background_image_path = VALUES(background_image_path),
                    points_pt = VALUES(points_pt);
                """
            ),
            {
                "id": relation["id"],
                "drawing_id": relation["drawing_id"],
                "table_figure_id": relation["table_figure_id"],
                "background_image_size": json.dumps(relation.get("background_image_size")) if relation.get("background_image_size") else None,
                "background_image_path": relation.get("background_image_path"),
                "points_pt": json.dumps(relation.get("points_pt")) if relation.get("points_pt") else None,
            },
        )
    print(f"Drawing-figure relations seeded successfully! ({len(drawing_figure_relations)} relations)")

    # Insert Drawing-Floor Relations
    print("Seeding drawing-floor relations...")
    for relation in drawing_floor_relations:
        conn.execute(
            text(
                """
                INSERT INTO drawing_floor_relation (id, drawing_id, floor_id, background_image_size, background_image_path, points_pt)
                VALUES (:id, :drawing_id, :floor_id, :background_image_size, :background_image_path, :points_pt)
                ON DUPLICATE KEY UPDATE
                    drawing_id = VALUES(drawing_id),
                    floor_id = VALUES(floor_id),
                    background_image_size = VALUES(background_image_size),
                    background_image_path = VALUES(background_image_path),
                    points_pt = VALUES(points_pt);
                """
            ),
            {
                "id": relation["id"],
                "drawing_id": relation["drawing_id"],
                "floor_id": relation["floor_id"],
                "background_image_size": json.dumps(relation.get("background_image_size")) if relation.get("background_image_size") else None,
                "background_image_path": relation.get("background_image_path"),
                "points_pt": json.dumps(relation.get("points_pt")) if relation.get("points_pt") else None,
            },
        )
    print(f"Drawing-floor relations seeded successfully! ({len(drawing_floor_relations)} relations)")

    # Insert Drawing-Room Relations
    print("Seeding drawing-room relations...")
    for relation in drawing_room_relations:
        conn.execute(
            text(
                """
                INSERT INTO drawing_room_relation (id, drawing_id, room_id, background_image_size, background_image_path, points_pt)
                VALUES (:id, :drawing_id, :room_id, :background_image_size, :background_image_path, :points_pt)
                ON DUPLICATE KEY UPDATE
                    drawing_id = VALUES(drawing_id),
                    room_id = VALUES(room_id),
                    background_image_size = VALUES(background_image_size),
                    background_image_path = VALUES(background_image_path),
                    points_pt = VALUES(points_pt);
                """
            ),
            {
                "id": relation["id"],
                "drawing_id": relation["drawing_id"],
                "room_id": relation["room_id"],
                "background_image_size": json.dumps(relation.get("background_image_size")) if relation.get("background_image_size") else None,
                "background_image_path": relation.get("background_image_path"),
                "points_pt": json.dumps(relation.get("points_pt")) if relation.get("points_pt") else None,
            },
        )
    print(f"Drawing-room relations seeded successfully! ({len(drawing_room_relations)} relations)")

    # Insert Equipment-Figure Relations
    print("Seeding equipment-figure relations...")
    for relation in equipment_figure_relations:
        conn.execute(
            text(
                """
                INSERT INTO equipment_figure_relation (id, equipment_id, table_figure_id, background_image_size, background_image_path, points_pt)
                VALUES (:id, :equipment_id, :table_figure_id, :background_image_size, :background_image_path, :points_pt)
                ON DUPLICATE KEY UPDATE
                    equipment_id = VALUES(equipment_id),
                    table_figure_id = VALUES(table_figure_id),
                    background_image_size = VALUES(background_image_size),
                    background_image_path = VALUES(background_image_path),
                    points_pt = VALUES(points_pt);
                """
            ),
            {
                "id": relation["id"],
                "equipment_id": relation["equipment_id"],
                "table_figure_id": relation["table_figure_id"],
                "background_image_size": json.dumps(relation.get("background_image_size")) if relation.get("background_image_size") else None,
                "background_image_path": relation.get("background_image_path"),
                "points_pt": json.dumps(relation.get("points_pt")) if relation.get("points_pt") else None,
            },
        )
    print(f"Equipment-figure relations seeded successfully! ({len(equipment_figure_relations)} relations)")

    # Insert Equipment-Room Relations
    print("Seeding equipment-room relations...")
    for relation in equipment_room_relations:
        conn.execute(
            text(
                """
                INSERT INTO equipment_room_relation (id, equipment_id, room_id, background_image_size, background_image_path, points_pt)
                VALUES (:id, :equipment_id, :room_id, :background_image_size, :background_image_path, :points_pt)
                ON DUPLICATE KEY UPDATE
                    equipment_id = VALUES(equipment_id),
                    room_id = VALUES(room_id),
                    background_image_size = VALUES(background_image_size),
                    background_image_path = VALUES(background_image_path),
                    points_pt = VALUES(points_pt);
                """
            ),
            {
                "id": relation["id"],
                "equipment_id": relation["equipment_id"],
                "room_id": relation["room_id"],
                "background_image_size": json.dumps(relation.get("background_image_size")) if relation.get("background_image_size") else None,
                "background_image_path": relation.get("background_image_path"),
                "points_pt": json.dumps(relation.get("points_pt")) if relation.get("points_pt") else None,
            },
        )
    print(f"Equipment-room relations seeded successfully! ({len(equipment_room_relations)} relations)")

    # Insert Floor-Room Relations
    print("Seeding floor-room relations...")
    for relation in floor_room_relations:
        conn.execute(
            text(
                """
                INSERT INTO floor_room_relation (id, floor_id, room_id, background_image_size, background_image_path, points_pt)
                VALUES (:id, :floor_id, :room_id, :background_image_size, :background_image_path, :points_pt)
                ON DUPLICATE KEY UPDATE
                    floor_id = VALUES(floor_id),
                    room_id = VALUES(room_id),
                    background_image_size = VALUES(background_image_size),
                    background_image_path = VALUES(background_image_path),
                    points_pt = VALUES(points_pt);
                """
            ),
            {
                "id": relation["id"],
                "floor_id": relation["floor_id"],
                "room_id": relation["room_id"],
                "background_image_size": json.dumps(relation.get("background_image_size")) if relation.get("background_image_size") else None,
                "background_image_path": relation.get("background_image_path"),
                "points_pt": json.dumps(relation.get("points_pt")) if relation.get("points_pt") else None,
            },
        )
    print(f"Floor-room relations seeded successfully! ({len(floor_room_relations)} relations)")

    # Insert Notifications
    print("Seeding notifications...")
    for notification in notifications:
        conn.execute(
            text(
                """
                INSERT INTO notifications (id, job_id, generation_id, type, title, message, status, batch_number, error_details, actual_url, created_at, updated_at, read_at, deleted_at)
                VALUES (:id, :job_id, :generation_id, :type, :title, :message, :status, :batch_number, :error_details, :actual_url, :created_at, :updated_at, :read_at, :deleted_at)
                ON DUPLICATE KEY UPDATE
                    job_id = VALUES(job_id),
                    generation_id = VALUES(generation_id),
                    type = VALUES(type),
                    title = VALUES(title),
                    message = VALUES(message),
                    status = VALUES(status),
                    batch_number = VALUES(batch_number),
                    error_details = VALUES(error_details),
                    actual_url = VALUES(actual_url),
                    created_at = VALUES(created_at),
                    updated_at = VALUES(updated_at),
                    read_at = VALUES(read_at),
                    deleted_at = VALUES(deleted_at);
                """
            ),
            {
                "id": notification["id"],
                "job_id": notification["job_id"],
                "generation_id": notification["generation_id"],
                "type": notification["type"],
                "title": notification["title"],
                "message": notification["message"],
                "status": notification["status"],
                "batch_number": notification.get("batch_number"),
                "error_details": notification.get("error_details"),
                "actual_url": notification.get("actual_url"),
                "created_at": notification["created_at"],
                "updated_at": notification["updated_at"],
                "read_at": notification.get("read_at"),
                "deleted_at": notification.get("deleted_at"),
            },
        )
    print(f"Notifications seeded successfully! ({len(notifications)} notifications)")

    print("\n✅ Job Example seed completed successfully!")
    print(f"✅ Created Job: {job['name']} (ID: {job['id']})")
    print("✅ Connected 3 users to the job")
    print(f"✅ Created {len(files)} files")
    print(f"✅ Created {len(generations)} generations")
    print(f"✅ Created {len(floors)} floors")
    print(f"✅ Created {len(rooms)} rooms")
    print(f"✅ Created {len(table_figures)} table figures")
    print(f"✅ Created {len(equipments)} equipments")
    print(f"✅ Created {len(drawings)} drawings")
    print(f"✅ Created {len(notifications)} notifications")
    print("✅ Created all relation tables with matching foreign keys")

