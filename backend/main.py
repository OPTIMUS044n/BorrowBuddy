from sqlalchemy import inspect, text
from fastapi import FastAPI

from database import engine, Base
import models

from routes import auth_routes, item_routes, borrow_routes

app = FastAPI(
    title="BorrowBuddy API",
    description="Student Borrow and Return Platform",
    version="1.0"
)

# Create database tables
Base.metadata.create_all(bind=engine)
# Add return_date column to existing database if missing
inspector = inspect(engine)

if "borrow_requests" in inspector.get_table_names():
    columns = [
        column["name"]
        for column in inspector.get_columns("borrow_requests")
    ]

    if "return_date" not in columns:
        with engine.begin() as connection:
            connection.execute(
                text(
                    "ALTER TABLE borrow_requests "
                    "ADD COLUMN return_date DATETIME"
                )
            )

# Connect authentication routes
app.include_router(auth_routes.router)
app.include_router(item_routes.router)
app.include_router(borrow_routes.router)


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