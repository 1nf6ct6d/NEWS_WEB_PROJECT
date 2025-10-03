from fastapi import FastAPI
from app.routers import users, news, comments

app = FastAPI(title="News CRUD API", version="1.0.0")

@app.get("/ping")
def ping():
    return {"message": "Hello, Secure World"}

app.include_router(users.router)
app.include_router(news.router)
app.include_router(comments.router)
