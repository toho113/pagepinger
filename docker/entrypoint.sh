#!/bin/sh

# Exit on error
set -e

# Wait for the database to be ready
echo "Waiting for database..."
while ! pg_isready -h "$DB_HOST" -p "$DB_PORT" -q -U "$DB_USER"; do
  >&2 echo "Postgres is unavailable - sleeping"
  sleep 1
done

# Apply database migrations
echo "Apply database migrations"
python manage.py migrate

# If no command is provided, start the checker and server
if [ $# -eq 0 ]; then
    echo "Starting periodic checker..."
    # Using a slightly more robust loop that won't exit if one check fails
    (while true; do 
        python manage.py check_queries || echo "Checker command failed"
        echo "Sleeping for 60s..."
        sleep 60
    done) &

    echo "Starting server"
    exec python manage.py runserver 0.0.0.0:8000
else
    # Run the provided command
    exec "$@"
fi
