# Web Regex Monitor

Web Regex Monitor is a Django-based web application that periodically checks a list of web pages for a given regular expression. If a match is found, it can send notifications via email or webhook.

## Features

*   Add, delete, and toggle web page queries.
*   Specify a URL, a regex pattern, and a check interval for each query.
*   Background task checks active queries periodically.
*   Notifications via email and webhooks (e.g., for MS Teams or Slack).
*   Simple web interface built with Django, HTMX, and Bootstrap.

## Getting Started

These instructions will get you a copy of the project up and running on your local machine for development and testing purposes.

### Prerequisites

*   Docker
*   Docker Compose (v2)

### Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/your-username/web-regex-monitor.git
    cd web-regex-monitor
    ```

2.  **Create the environment file:**
    Copy the example environment file and fill in the required values.
    ```bash
    cp .env.example .env
    ```
    You will need to provide:
    *   `SECRET_KEY`: A long, random string for Django's security.
    *   `DB_NAME`, `DB_USER`, `DB_PASSWORD`: Credentials for the PostgreSQL database.
    *   `SELENIUM_URL`: The URL of the Selenium Grid.
    *   (Optional) SMTP server details for email notifications.

3.  **Build and run the application:**
    ```bash
    docker compose up --build -d
    ```
    This command builds the Docker images, starts the services (database, web server, nginx), and runs database migrations.

4.  **Create a superuser:**
    To access the Django admin panel, you'll need to create a superuser account.
    ```bash
    docker compose run --rm --entrypoint "" web python manage.py createsuperuser
    ```
    Follow the prompts to set a username, email, and password.

    **Note for non-interactive environments:** If the above command fails, you can create a superuser non-interactively by setting environment variables. First, add these to your `.env` file:
    ```
    DJANGO_SUPERUSER_USERNAME=admin
    DJANGO_SUPERUSER_EMAIL=admin@example.com
    DJANGO_SUPERUSER_PASSWORD=your_secure_password
    ```
    Then, run the following command:
    ```bash
    docker compose run --rm --entrypoint "" web python manage.py createsuperuser --no-input
    ```

5.  **Access the application:**
    *   The web interface will be available at [http://localhost:80](http://localhost:80).
    *   The Django admin panel will be at [http://localhost:80/admin](http://localhost:80/admin).

## Usage

*   Navigate to the main page to see the list of queries.
*   Use the form to add new queries to monitor.
*   Use the "Toggle" and "Delete" buttons to manage existing queries.
*   To configure notifications, use the Django admin panel to create `NotificationSetting` objects and associate them with your queries.

## Running the Checker Manually

You can manually trigger the query check by running the management command:
```bash
docker compose run --rm --entrypoint "" web python manage.py check_queries
```

## Selenium Integration

This application can use Selenium to render JavaScript on web pages before checking for a regex match. This is useful for websites that load content dynamically.

To use this feature, you need to have a Selenium Grid running and accessible to the application. The `docker-compose.yml` file includes a service for a standalone Chrome browser, which can be used for this purpose.

When adding or editing a query, you can check the "Use Selenium" box to enable this feature for that specific query.
