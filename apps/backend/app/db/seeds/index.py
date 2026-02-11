import asyncio
import uuid

import uvloop
from sqlalchemy import create_engine, text

from app.core.config import Environment, get_config
from app.db.seeds.buildings import buildings
from app.db.seeds.job_example.job import job as job_example
from app.db.seeds.job_example.run import run_seed as run_seed_job_example
from app.db.seeds.users import users

uvloop.install()

# Use MySQL database URL
DB_URL = get_config().database.url


async def seed_data():
    # Full seeding is only for LOCAL environment (use minimal.py for AWS environments)
    config = get_config()
    if config.environment != Environment.LOCAL:
        print(f"⚠️  Full seeding is only allowed in LOCAL environment. Current environment: {config.environment.value}")
        print("For AWS environments, use minimal.py instead.")
        print("Skipping full database seeding...")
        return

    print(f"✓ Environment check passed: {config.environment.value}")
    print("Proceeding with database seeding...")

    try:
        engine = create_engine(DB_URL, echo=False)
        with engine.begin() as conn:
            # Insert Users with timestamps
            print("Seeding users...")
            for user in users:
                conn.execute(
                    text(
                        """
                        INSERT INTO users (id, email_address, password, first_name, last_name, role, created_at, updated_at)
                        SELECT :id, :email_address, :password, :first_name, :last_name, :role, :created_at, :updated_at
                        WHERE NOT EXISTS (
                            SELECT 1 FROM users WHERE email_address = :email_address
                        );
                        """
                    ),
                    {
                        "id": user["id"],
                        "email_address": user["email_address"],
                        "password": user["password"],
                        "first_name": user["first_name"],
                        "last_name": user["last_name"],
                        "role": user["role"],
                        "created_at": user["created_at"],
                        "updated_at": user["updated_at"],
                    },
                )
            print("Users seeded successfully!")

            # Insert Buildings with timestamps
            print("Seeding buildings...")
            for building in buildings:
                conn.execute(
                    text(
                        """
                        INSERT INTO buildings (id, name, created_at, updated_at, deleted_at)
                        SELECT :id, :name, :created_at, :updated_at, :deleted_at
                        WHERE NOT EXISTS (
                            SELECT 1 FROM buildings WHERE id = :id
                        );
                        """
                    ),
                    {
                        "id": building["id"],
                        "name": building["name"],
                        "created_at": building["created_at"],
                        "updated_at": building["updated_at"],
                        "deleted_at": building["deleted_at"],
                    },
                )
            print("Buildings seeded successfully!")

            run_seed_job_example(conn=conn)

            # Create user-job associations
            print("Creating user-job associations...")
            # Associate admin with job example
            conn.execute(
                text(
                    """
                    INSERT INTO job_user_relation (id, user_id, job_id, type)
                    SELECT :id, :user_id, :job_id, 'STAFF'
                    WHERE NOT EXISTS (
                        SELECT 1 FROM job_user_relation
                        WHERE user_id = :user_id AND job_id = :job_id
                    );
                    """
                ),
                {
                    "id": str(uuid.uuid4()),  # Generate UUID in Python
                    "user_id": users[0]["id"],  # Admin
                    "job_id": job_example["id"],
                },
            )

            # Associate manager with job example
            conn.execute(
                text(
                    """
                    INSERT INTO job_user_relation (id, user_id, job_id, type)
                    SELECT :id, :user_id, :job_id, 'STAFF'
                    WHERE NOT EXISTS (
                        SELECT 1 FROM job_user_relation
                        WHERE user_id = :user_id AND job_id = :job_id
                    );
                    """
                ),
                {
                    "id": str(uuid.uuid4()),  # Generate UUID in Python
                    "user_id": users[1]["id"],  # Manager
                    "job_id": job_example["id"],
                },
            )

            # Associate editor with job example
            conn.execute(
                text(
                    """
                    INSERT INTO job_user_relation (id, user_id, job_id, type)
                    SELECT :id, :user_id, :job_id, 'STAFF'
                    WHERE NOT EXISTS (
                        SELECT 1 FROM job_user_relation
                        WHERE user_id = :user_id AND job_id = :job_id
                    );
                    """
                ),
                {
                    "id": str(uuid.uuid4()),  # Generate UUID in Python
                    "user_id": users[2]["id"],  # Editor
                    "job_id": job_example["id"],
                },
            )

            print("User-job associations created successfully!")

    except Exception as e:
        print(f"Error seeding data: {e}")
    finally:
        engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_data())
    print("Database seeding completed!")
