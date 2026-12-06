from fastapi import FastAPI

from database import engine, Base
import models

from routes import auth_routes, item_routes

app = FastAPI(
    title="BorrowBuddy API",
    description="Student Borrow and Return Platform",
    version="1.0"
)

# Create database tables
Base.metadata.create_all(bind=engine)

# Connect authentication routes
app.include_router(auth_routes.router)
app.include_router(item_routes.router)


@app.get("/")
def home():
    return {
        "message": "Welcome to BorrowBuddy!",
        "status": "Application is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }