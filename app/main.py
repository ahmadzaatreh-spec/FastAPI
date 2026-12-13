import json
from pathlib import Path
from fastapi import FastAPI, Query, HTTPException, status
from app.schemas import PostRead, PostPage
from datetime import datetime, timezone
from app.schemas import PostCreate, PostRead, PostPage
from fastapi.middleware.cors import CORSMiddleware


DATA_PATH = Path(__file__).resolve().parent.parent / "mock-data.json"

with open(DATA_PATH) as file:
    data = json.load(file)

POSTS = data["posts"]
AUTHORS = data["authors"]
CATEGORIES = data["categories"]

app = FastAPI(
    title="My First Project",
    description="This is my first FastAPI project",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/posts/{post_id}", response_model=PostRead)
def get_post(post_id: int):
    post = next((p for p in POSTS if p["id"] == post_id), None)

    if post is None:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Post not found"
        )
    
    return post


@app.get("/posts", response_model=PostPage)
def list_posts(
    q: str | None = None,
    category: str | None = None,
    author: int | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(6, ge=1, le=100)
):
    posts = POSTS.copy()

    if q:
        posts = [
            p for p in posts
            if q.lower() in p["title"].lower()
        ]

    if category:
        posts = [
            p for p in posts
            if p["category"] == category
        ]

    if author is not None:
        posts = [
            p for p in posts
            if p["author_id"] == author
        ]

    total = len(posts)

    page = min(page, max(1, (total + page_size - 1) // page_size))

    start = (page - 1) * page_size
    end = start + page_size

    return {
        "items": posts[start:end],
        "total": total,
        "page": page,
        "page_size": page_size
    }
@app.post("/posts", response_model=PostRead, status_code=status.HTTP_201_CREATED)
def create_post(post: PostCreate):

    new_post = {
        **post.model_dump(),
        "id": max((p["id"] for p in POSTS), default=0) + 1,
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    POSTS.append(new_post)

    with open(DATA_PATH, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

    return new_post



@app.get("/authors")
def get_authors():
    return AUTHORS


@app.get("/categories")
def get_categories():
    return CATEGORIES