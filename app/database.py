import os
from sqlmodel import create_engine, SQLModel
from dotenv import load_dotenv

# Import all of our database models
from . import models

# Load environment variables from the .env file
load_dotenv()

# Get the database URL from the environment variable
DATABASE_URL = os.environ.get("DATABASE_URL")

# Create the engine with your database URL
engine = create_engine(DATABASE_URL)

def create_db_and_tables():
    """
    Creates the database tables based on the SQLModel schemas.
    """
    print("Creating database and tables...")
    SQLModel.metadata.create_all(engine)
    print("✅ Tables created successfully!")