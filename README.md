# DevBlog — Backend

A RESTful API for a blogging platform built with FastAPI, PostgreSQL, SQLAlchemy, and Redis.

## Technologies

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Alembic
- Redis
- Docker and Docker Compose
- JWT authentication
- Argon2id password hashing

## Features

- User registration with administrator approval.
- Authentication and role-based authorization.
- JWT session management and revocation.
- User and registration management.
- Blog post creation, retrieval, updating, and deletion.
- Author and category management.
- Post filtering and pagination.
- Redis-based endpoint rate limiting.
- Database migrations.
- Centralized validation and error handling.

## Architecture

The application follows a layered architecture:

Router → Service → Repository → Database

- **Routers:** Handle HTTP requests and responses.
- **Services:** Implement business logic.
- **Repositories:** Manage database operations.
- **Models:** Define database entities.
- **Schemas:** Validate request and response data.
- **Core:** Contains security, dependencies, and rate-limiting utilities.

## Getting Started

### Prerequisites

- Docker
- Docker Compose
- Git

### Environment Configuration

Copy the environment template:

```bash
cp .env.example .env
```

Configure the database credentials and generate a JWT secret:

```bash
openssl rand -hex 32
```

Set the generated value as `JWT_SECRET_KEY` in `.env`.

### Start the Application

```bash
docker compose up --build -d
```

Database migrations are applied automatically when the development API container starts.

### Create an Administrator

```bash
docker compose exec api python -m app.scripts.create_admin
```

Follow the script's instructions to configure the administrator account.

## API Documentation

- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

| Method | Endpoint | Access |
|---|---|---|
| GET | /health | Public |
| POST | /auth/signup | Public |
| POST | /auth/login | Public |
| POST | /auth/logout | Authenticated |
| GET | /auth/me | Authenticated |
| GET | /posts | Authenticated |
| GET | /posts/{id} | Authenticated |
| POST | /posts | Admin |
| PATCH | /posts/{id} | Admin |
| DELETE | /posts/{id} | Admin |
| GET | /authors | Authenticated |
| GET | /authors/{id} | Authenticated |
| POST | /authors | Admin |
| GET | /categories | Authenticated |
| GET | /categories/{id} | Authenticated |
| POST | /categories | Admin |
| GET | /admin/users/ | Admin |
| GET | /admin/users/{id} | Admin |
| PATCH | /admin/users/{id} | Admin |
| PATCH | /admin/users/{id}/role | Admin |
| POST | /admin/users/{id}/revoke-sessions | Admin |
| GET | /admin/registrations/ | Admin |
| GET | /admin/registrations/{id} | Admin |
| PATCH | /admin/registrations/{id}/confirm | Admin |
| PATCH | /admin/registrations/{id}/reject | Admin |
| DELETE | /admin/registrations/{id} | Admin |

## Roles and Permissions

### User

- Browse and read blog posts.
- View their profile.
- Log out.

### Administrator

- Create, update, and delete posts.
- Manage users and their roles.
- Enable or disable user accounts.
- Approve, reject, and delete registration requests.
- Revoke user sessions.

## Security

- Passwords are hashed using Argon2id.
- JWT access tokens have a configurable expiration.
- Sessions support server-side revocation.
- Protected endpoints validate authentication and permissions.
- Redis provides backend endpoint rate limiting.
- Sensitive environment variables are excluded from Git.
- The API container runs as a non-root user.

## Useful Commands

Check running containers:

```bash
docker compose ps
```

View API logs:

```bash
docker compose logs -f api
```

Check database migrations:

```bash
docker compose exec api alembic current
```

Apply database migrations:

```bash
docker compose exec api alembic upgrade head
```

Check dependency compatibility:

```bash
docker compose exec api pip --no-cache-dir check
```

Stop the application:

```bash
docker compose down
```

## Deployment

The included Docker Compose configuration is intended for local development. Production deployment requires separate configuration, HTTPS, secure secret management, private database and Redis networking, and appropriate proxy settings.