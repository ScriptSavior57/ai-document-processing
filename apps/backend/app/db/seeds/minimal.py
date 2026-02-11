import asyncio

import uvloop
from sqlalchemy import create_engine, text

from app.core.config import get_config
from app.db.seeds.users import users

uvloop.install()

# Use MySQL database URL
DB_URL = get_config().database.url


async def seed_minimal_data():
    """
    Initial user seeding for all environments.
    Seeds essential users: ADMIN and EDITOR.
    """
    config = get_config()
    print(f"🌱 Starting initial user seeding for environment: {config.environment.value}")
    print("Proceeding with essential user seeding...")

    try:
        engine = create_engine(DB_URL, echo=False)
        with engine.begin() as conn:
            # Insert only essential users: ADMIN and EDITOR
            print("Seeding essential users (ADMIN and EDITOR)...")

            # Seed ADMIN user (first user)
            admin_user = users[0]  # admin@test.jp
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
                    "id": admin_user["id"],
                    "email_address": admin_user["email_address"],
                    "password": admin_user["password"],
                    "first_name": admin_user["first_name"],
                    "last_name": admin_user["last_name"],
                    "role": admin_user["role"],
                    "created_at": admin_user["created_at"],
                    "updated_at": admin_user["updated_at"],
                },
            )
            print("✓ ADMIN user seeded:", admin_user['email_address'])

            # Seed EDITOR user (third user - skip manager for minimal setup)
            editor_user = users[2]  # editor@test.jp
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
                    "id": editor_user["id"],
                    "email_address": editor_user["email_address"],
                    "password": editor_user["password"],
                    "first_name": editor_user["first_name"],
                    "last_name": editor_user["last_name"],
                    "role": editor_user["role"],
                    "created_at": editor_user["created_at"],
                    "updated_at": editor_user["updated_at"],
                },
            )
            print("✓ EDITOR user seeded:", editor_user['email_address'])

            print("✅ Essential user seeding completed successfully!")
            print("📋 Seeded users:")
            print("   - ADMIN:", admin_user['email_address'])
            print("   - EDITOR:", editor_user['email_address'])
            print("   - Password for both: Example@123")

    except Exception as e:
        print(f"❌ Error during user seeding: {e}")
        raise
    finally:
        engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_minimal_data())
    print("🎉 Essential user seeding process completed!")
