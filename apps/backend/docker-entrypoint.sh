#!/bin/bash
set -e

echo "🚀 Starting Docker entrypoint script"

# Wait for MySQL to be ready
echo "Waiting for MySQL to be ready..."
for i in {1..30}; do
  if mysqladmin ping -h "$MYSQL_HOST" -P 3306 -u"$MYSQL_USER" -p"$MYSQL_PASSWORD" --protocol=TCP --silent; then
    echo "MySQL is ready!"
    break;
  fi;
  echo "MySQL is not ready yet... waiting 5 seconds..."
  sleep 30;
  if [ $i -eq 30 ]; then
    echo "Timed out waiting for MySQL"
    exit 1;
  fi;
done

# Run migrations
echo "Running migrations..."
poetry run alembic upgrade head

# Seed database based on environment
echo "Seeding database..."
if [ "$ENVIRONMENT" = "local" ]; then
    echo "🌱 Running full seeding for local environment..."
    poetry run python app/db/seeds/index.py
else
    echo "🌱 Running initial user seeding..."
    poetry run python app/db/seeds/minimal.py
fi

# Execute command passed to entrypoint
echo "Starting application..."
exec "$@" 