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
| `POSTGRES_DB` | `fastapi` |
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
Database: fastapi
User: fastapi
Password: fastapi
```
