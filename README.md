# flask-docapi

Internal REST API for document management across departments (HR, Finance, Legal).

Handles authentication, role-based access control (admin / user / viewer), and file storage with per-user quotas.

## Stack

- Python 3.11+
- Flask 3 + Flask-SQLAlchemy
- JWT (RS256) for authentication
- SQLite (development) / PostgreSQL (production)

## Setup

```bash
pip install -r requirements.txt
python keys/generate_keys.py
python run.py
```

## API Overview

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/auth/register | Create account |
| POST | /api/auth/login | Get JWT token |
| POST | /api/auth/reset-request | Request password reset |
| POST | /api/auth/reset-password | Reset password with token |
| GET | /api/documents/ | List own documents |
| POST | /api/documents/upload | Upload a file |
| GET | /api/documents/:id | Download a file |
| DELETE | /api/documents/:id | Delete a file |
| GET | /api/users/profile | Get own profile |
| PUT | /api/users/profile | Update own profile |
| GET | /api/users/admin/users | List all users (admin) |
| PUT | /api/users/admin/users/:id/role | Set user role (admin) |

## Running Tests

```bash
pip install -r requirements.txt
pytest tests/ -v
```
