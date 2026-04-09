# Task Management System API (DRF)

Backend intern assignment implemented using Django REST Framework with JWT authentication, role-based access control (RBAC), soft delete, filtering, search, and pagination.

## Tech Stack
- Python
- Django
- Django REST Framework
- SimpleJWT
- django-filter

## Implemented Features

### 1. Custom User Model
- Email-based authentication (`USERNAME_FIELD = 'email'`)
- No username field
- Fields:
  - `email` (unique)
  - `full_name`
  - `role` (`admin` / `user`)
  - `date_joined`
  - `is_active`
  - `is_staff`
- Custom manager with:
  - `create_user()`
  - `create_superuser()`

### 2. Authentication (JWT)
- Register endpoint
- Login endpoint (access + refresh)
- Refresh endpoint
- Inactive users cannot authenticate

### 3. RBAC
- Admin can:
  - Create tasks
  - Delete tasks
  - View/update any task
  - View all comments
  - Soft delete users
- User can:
  - View only assigned tasks
  - Update status of own tasks only
  - Add comments only on own assigned tasks
  - View comments on own tasks

### 4. Task and Comment Management
- Task model with status choices:
  - `todo`
  - `in_progress`
  - `done`
- Status progression enforced:
  - `todo -> in_progress -> done`
- Comment model linked to task and author

### 5. Soft Delete
- `PATCH /users/{id}/soft-delete/`
- Sets `is_active=False` only (no hard delete)
- Self-deactivation by admin is blocked
- Task serializer includes `assigned_to_inactive`

### 6. Bonus Requirements
- Filtering tasks by `status`, `assigned_to`
- Search tasks by `title` and `description`
- Page number pagination (`PAGE_SIZE=10`)
- Basic tests for auth and tasks

## Project Structure

- `taskmanager/` core settings and root urls
- `users/` custom user, auth, user management
- `tasks/` task and comment APIs
- `tests/` assignment test modules

## API Endpoints

### Auth
- `POST /auth/register/`
- `POST /auth/login/`
- `POST /auth/token/refresh/`

### Users
- `GET /users/` (admin only)
- `PATCH /users/{id}/soft-delete/` (admin only)

### Tasks
- `POST /tasks/` (admin only)
- `GET /tasks/` (admin: all, user: own)
- `GET /tasks/{id}/` (admin any, user own)
- `PATCH /tasks/{id}/` (admin only)
- `PATCH /tasks/{id}/status/` (assignee only)
- `DELETE /tasks/{id}/` (admin only)

### Comments
- `POST /tasks/{id}/comments/` (assignee only)
- `GET /tasks/{id}/comments/` (admin any, user own task)

## Setup Instructions

1. Clone repository and open project directory.
2. Create and activate virtual environment.
3. Install dependencies:
   - `pip install -r requirements.txt`
4. Create `.env` file with:
   - `SECRET_KEY=your-secret-key`
5. Apply migrations:
   - `python manage.py migrate`
6. Run server:
   - `python manage.py runserver`

## Run Tests

- `python manage.py test tests.test_auth tests.test_tasks -v 2`

## Notes for Evaluator
- The API uses JWT Bearer tokens for protected endpoints.
- `/users/` returns:
  - `401` without token
  - `403` for non-admin authenticated user
  - `200` for admin
