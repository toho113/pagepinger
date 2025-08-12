# Project Progress

## Phase 1: Project Scaffolding & Dockerization

*   [x] **Step 1.1: Initial Files**
*   [x] **Step 1.2: Docker Setup**
*   [x] **Step 1.3: Django Project & App**
*   [x] **Step 1.4: Configuration (`settings.py`)**
*   [x] **Step 1.5: Nginx Configuration**

## Phase 2: Data Models & Admin Interface

*   [x] **Step 2.1: Create Models**
    *   [x] `Query` and `NotificationSetting` models defined in `monitor/models.py`.
*   [x] **Step 2.2: Database Migrations**
    *   [x] Migrations created and applied.
*   [x] **Step 2.3: Configure Admin Panel**
    *   [x] `Query` and `NotificationSetting` models registered in `monitor/admin.py`.
*   [x] **Step 2.4: Create Superuser**
    *   [x] Skipped due to interactive nature. User can run `docker compose run --rm web python manage.py createsuperuser` manually.
