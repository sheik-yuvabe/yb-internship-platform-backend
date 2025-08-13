from fastapi import FastAPI
from .database import create_db_and_tables

app = FastAPI()

@app.on_event("startup")
def on_startup():
    """
    This function runs when the FastAPI application starts up.
    """
    create_db_and_tables()

@app.get("/")
def read_root():
    """
    A simple root endpoint to show that the app is running.
    """
    return {"message": "Welcome to the YB Internship Platform Backend!"}