#!/bin/bash
set -e

echo "🚀 Starting batch job entrypoint script"

# Wait for MySQL to be ready
echo "Waiting for MySQL to be ready..."
for i in {1..30}; do
  if mysqladmin ping -h "$MYSQL_HOST" -P "$MYSQL_PORT" -u "$MYSQL_USER" -p"$MYSQL_PASSWORD" --protocol=TCP --silent; then
    echo "MySQL is ready!"
    break;
  fi;
  echo "MySQL is not ready yet... waiting 5 seconds..."
  sleep 5;
  if [ $i -eq 30 ]; then
    echo "Timed out waiting for MySQL"
    exit 1;
  fi;
done

# Execute job
echo "Starting job..."
exec "$@" 