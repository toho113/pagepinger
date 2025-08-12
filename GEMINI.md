# Gemini Code Assistant Context

This document provides context for the Gemini Code Assistant to understand and effectively assist with this project.

## Project Overview

This is a **Django-based web application** called "Web Regex Monitor". Its primary purpose is to periodically check web pages for the presence of a given regular expression pattern.

The project is designed to be run with Docker and includes a web interface for managing the monitoring queries and notification settings.

**Key Technologies:**

*   **Backend:** Django
*   **Database:** PostgreSQL or MySQL
*   **Frontend:** Django Templates (potentially with TailwindCSS or HTMX)
*   **Notifications:** Email (SMTP) and MS Teams
*   **Deployment:** Docker Compose

## Building and Running

The project is intended to be run using Docker Compose. The following are the likely commands to build and run the application:

```bash
# TODO: Verify these commands once the Docker setup is in place.

# Build the Docker images
docker-compose build

# Start the services in detached mode
docker-compose up -d

# Stop the services
docker-compose down
```

## Development Conventions

*   **Code Style:** The project follows standard Django and Python coding conventions.
*   **Testing:** The specification mentions "basic test coverage for core functions," implying that tests are expected.
*   **Configuration:** Environment variables will be used for configuration, with an `.env.example` file to provide a template.
*   **Database Migrations:** Django's built-in migration system will be used to manage database schema changes.
