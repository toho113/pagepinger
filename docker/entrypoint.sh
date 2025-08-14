#!/bin/sh

# Exit on error
set -e

# Wait for the database to be ready
echo "Waiting for database..."
while ! pg_isready -h $DB_HOST -p $DB_PORT -q -U $DB_USER; do
  >&2 echo "Postgres is unavailable - sleeping"
  sleep 1
done

# Apply database migrations
echo "Apply database migrations"
python manage.py migrate

# Start the periodic checker in the background
echo "Starting periodic checker..."
(while true; do python manage.py check_queries; echo "Sleeping for 60s..."; sleep 60; done) &

# Start the Django server
echo "Starting server"
python manage.py runserver 0.0.0.0:8000
