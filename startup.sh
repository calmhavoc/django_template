#!/bin/bash

# Wait for PostgreSQL to be ready
# echo "Waiting for PostgreSQL to start..."
# while ! nc -z $DATABASE_HOST $DATABASE_PORT; do
#   sleep 0.5
# done
# echo "PostgreSQL started"

# Run Django migrations
echo "Running migrations..."
python manage.py migrate --noinput

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput

# Create admin user
echo "Creating admin user..."
python manage.py initadmin

# Start Gunicorn
echo "Starting Gunicorn..."
exec gunicorn --config gunicorn_config.py django_starterapp.wsgi:application
