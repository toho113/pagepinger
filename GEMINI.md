# Project Overview

This project is a Django-based web application called "Web Regex Monitor". Its purpose is to periodically check a list of web pages for a given regular expression. If a match is found, it can send notifications via email or webhook.

The application uses a PostgreSQL database to store the queries and notification settings. The backend is built with Django and the frontend uses HTMX and Bootstrap for a simple, reactive user interface. The application is containerized using Docker and uses Nginx as a reverse proxy.

## Building and Running

The project is designed to be run with Docker and Docker Compose.

**1. Environment Setup:**

First, create a `.env` file by copying the example file:

```bash
cp .env.example .env
```

You will need to fill in the following variables in the `.env` file:
*   `SECRET_KEY`: A long, random string for Django's security.
*   `DB_NAME`, `DB_USER`, `DB_PASSWORD`: Credentials for the PostgreSQL database.
*   (Optional) SMTP server details for email notifications.

**2. Build and Run the Application:**

To build and run the application in detached mode, use the following command:

```bash
docker compose up --build -d
```

This command will:
*   Build the Docker image for the web application.
*   Start the PostgreSQL database service.
*   Start the Django web application service.
*   Start the Nginx reverse proxy service.
*   Apply database migrations.
*   Start a background process that periodically checks the registered queries.

**3. Create a Superuser:**

To access the Django admin panel, you need to create a superuser:

```bash
docker compose run --rm --entrypoint "" web python manage.py createsuperuser
```

Follow the prompts to set a username, email, and password.

**4. Accessing the Application:**

*   **Web Interface:** [http://localhost:80](http://localhost:80)
*   **Django Admin:** [http://localhost:80/admin](http://localhost:80/admin)

**5. Running the Checker Manually:**

You can manually trigger the query check by running the management command:

```bash
docker compose run --rm --entrypoint "" web python manage.py check_queries
```

## Development Conventions

*   **Dependencies:** Python dependencies are managed in `requirements.txt`.
*   **Database:** The application uses a PostgreSQL database. The schema is defined in `monitor/models.py`.
*   **Background Tasks:** A simple background task is implemented in `entrypoint.sh` which calls the `check_queries` management command every 60 seconds.
*   **Frontend:** The frontend is built with Django templates, HTMX, and Bootstrap. Partial templates are used for dynamic updates.
*   **Configuration:** Application configuration is managed through environment variables, as defined in `web_regex_monitor/settings.py`.
*   **Views:** The application uses function-based views.
*   **Forms:** Django forms are used for user input.
*   **Routing:** URL routing is defined in `web_regex_monitor/urls.py` and `monitor/urls.py`.
