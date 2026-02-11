#!/bin/bash
set -e

# echo "🚀 Starting Docker entrypoint script"

# # Wait for MySQL to be ready
# echo "Waiting for MySQL to be ready..."
# for i in {1..30}; do
#   if mysqladmin ping -h "$MYSQL_HOST" -P 3306 -u"$MYSQL_USER" -p"$MYSQL_PASSWORD" --protocol=TCP --silent; then
#     echo "MySQL is ready!"
#     break;
#   fi;
#   echo "MySQL is not ready yet... waiting 5 seconds..."
#   sleep 30;
#   if [ $i -eq 30 ]; then
#     echo "Timed out waiting for MySQL"
#     exit 1;
#   fi;
# done

# # Run migrations
# echo "Running migrations..."
# poetry run alembic upgrade head

# # Seed database
# echo "Seeding database..."
# poetry run python app/db/seeds/index.py

# # Execute command passed to entrypoint
# echo "Starting application..."
# exec "$@" 

echo "🚀 Starting Docker entrypoint script"
echo "Sleeping inifinity to keep the container running"
sleep infinity