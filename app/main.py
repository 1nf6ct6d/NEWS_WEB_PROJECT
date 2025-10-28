from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s - %(message)s",
)

from app.api.routers.auth import router as auth_router
from app.api.routers.users import router as users_router
from app.api.routers.news import router as news_router
from app.api.routers.comments import router as comments_router

from app.core.auth_deps import get_current_user, require_role
from app.models.user import UserRole

app = FastAPI(title="News API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost", "http://127.0.0.1", "http://localhost:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/ping")
def ping():
    return {"message": "pong"}

@app.get("/")
def root():
    return {"message": "Welcome to News API"}

app.include_router(auth_router)

app.include_router(
    users_router,
    dependencies=[Depends(require_role(UserRole.admin))],
)

app.include_router(
    news_router,
    dependencies=[Depends(get_current_user)],
)
app.include_router(
    comments_router,
    dependencies=[Depends(get_current_user)],
)
