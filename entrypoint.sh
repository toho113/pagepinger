#!/bin/sh

# Exit on error
set -e

# Apply database migrations
echo "Apply database migrations"
python manage.py migrate

# Start the periodic checker in the background
echo "Starting periodic checker..."
(while true; do python manage.py check_queries; echo "Sleeping for 60s..."; sleep 60; done) &

# Start the Django server
echo "Starting server"
python manage.py runserver 0.0.0.0:8000
