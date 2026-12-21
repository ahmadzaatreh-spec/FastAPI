from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.routers.authors import router as authors_router
from app.routers.categories import router as categories_router
from app.routers.posts import router as posts_router
from app.routers.auth import router as auth_router
from app.routers.registrations import router as registrations_router
from app.routers.users import router as users_router

app = FastAPI(title="Dev-Blog API", version="1.0.0")
app.include_router(registrations_router)
app.include_router(auth_router)
app.include_router(users_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(posts_router)
app.include_router(authors_router)
app.include_router(categories_router)


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "healthy"}
