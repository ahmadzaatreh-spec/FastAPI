# Dev-Blog API

A database-backed FastAPI backend for authors, categories, and blog posts.

## Technologies

- FastAPI
- Uvicorn
- PostgreSQL 16
- SQLAlchemy 2.0
- Psycopg 3
- Pydantic 2
- Docker Compose

## Project structure

```text
app/
├── database.py
├── main.py
├── seed.py
├── models/
│   ├── author.py
│   ├── category.py
│   └── post.py
├── repositories/
│   ├── authors.py
│   ├── categories.py
│   └── posts.py
├── schemas/
│   ├── author.py
│   ├── category.py
│   └── post.py
├── services/
│   ├── authors.py
│   ├── categories.py
│   └── posts.py
└── routers/
    ├── authors.py
    ├── categories.py
    └── posts.py
```

## Database relationships

- One author can have many posts.
- One category can have many posts.
- Every post belongs to one author and one category.
- `posts.author_id` references `authors.id`.
- `posts.category_id` references `categories.id`.

## Environment variables

Copy the example file and keep secrets out of source control:

```bash
cp .env.example .env
```

| Variable | Example |
|---|---|
| `POSTGRES_USER` | `fastapi` |
| `POSTGRES_PASSWORD` | `fastapi` |
| `POSTGRES_DB` | Set in `.env` |
| `POSTGRES_HOST` | `db` |
| `POSTGRES_PORT` | `5432` |

## Docker

Build and start the API and PostgreSQL:

```bash
docker compose up --build -d
```

Stop the containers while preserving PostgreSQL data:

```bash
docker compose down
```

Do not use `docker compose down -v`.

The API container waits for PostgreSQL to become healthy, runs
`alembic upgrade head`, and starts Uvicorn only if migrations succeed.

## Seed development data

The API container mounts the project-root `mock-data.json` read-only as
`/app/mock-data.json`. The seeder reads this file using the `MOCK_DATA_FILE`
configuration:

```bash
docker compose exec api python -m app.seed
```

The seeder preserves author and post IDs from the JSON, creates categories
from the JSON category names, parses timezone-aware `createdAt` values, and
synchronizes PostgreSQL sequences. It inserts data only when the authors,
categories, and posts tables are all empty. If any table already contains
records, it skips without changing or deleting anything. Seeding is not run
automatically at application startup.

## Integration tests

The test service is isolated behind the `test` Compose profile, so a normal
`docker compose up` does not run tests. Run the entire suite with:

```bash
docker compose run --build --rm --no-deps tests
```

The testing image installs production and development dependencies, includes
the backend and tests, then runs Pytest automatically. Testcontainers uses
the mounted Docker socket to start a temporary PostgreSQL 16 container; the
suite connects to its dynamically assigned address and never uses the
development database service or volume. The test runner and temporary
PostgreSQL container are cleaned up after the run, including normal test
failures. Coverage results are printed in the terminal.

The Docker socket grants the test container broad control of the host Docker
Engine and is effectively a host-level privilege. It is mounted only into the
dedicated `tests` service; run this service only with trusted test code and
build context, preferably on an isolated development machine or CI runner.

## Database migrations

Generate a migration after changing SQLAlchemy models:

```bash
docker compose exec api alembic revision --autogenerate -m "describe the change"
```

Migration files are stored in the workspace under `alembic/versions/`.
Review the generated `upgrade()` and `downgrade()` before applying them.

Apply pending migrations:

```bash
docker compose exec api alembic upgrade head
```

Check the currently applied revision and migration history:

```bash
docker compose exec api alembic current
docker compose exec api alembic history
```

Check whether model changes need a new migration:

```bash
docker compose exec api alembic check
```

Roll back one revision:

```bash
docker compose exec api alembic downgrade -1
```

Review the downgrade script and back up the database first. A downgrade may
remove tables or columns and their data.

## API

Swagger UI: http://localhost:8000/docs

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Check database connectivity |
| `GET` | `/authors` | List authors |
| `GET` | `/authors/{author_id}` | Get an author |
| `POST` | `/authors` | Create an author |
| `GET` | `/categories` | List category names |
| `GET` | `/categories/{category_id}` | Get a category |
| `POST` | `/categories` | Create a category |
| `GET` | `/posts` | Search, filter, and paginate posts |
| `GET` | `/posts/{post_id}` | Get a post |
| `POST` | `/posts` | Create a post |

`GET /posts` supports `q`, `category`, `author`, `page`, and `page_size`.

Example:

```text
GET /posts?q=testing&category=Testing&author=3&page=1&page_size=6
```

## Request examples

Create an author:

```json
{
  "name": "Emily Johnson",
  "role": "Frontend developer"
}
```

Create a category:

```json
{
  "name": "Docker"
}
```

Create a post:

```json
{
  "title": "Getting started with Docker",
  "body": "Docker packages an application and its dependencies.",
  "category": "Docker",
  "author_id": 1,
  "cover_image": null
}
```

## PostgreSQL

Connect from the host:

```text
Host: localhost
Port: 5432
Database: value of POSTGRES_DB in .env
User: value of POSTGRES_USER in .env
Password: value of POSTGRES_PASSWORD in .env
```
