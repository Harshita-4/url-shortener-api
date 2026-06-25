import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

load_dotenv()

# grab the database URL from .env file
DATABASE_URL = os.getenv("DATABASE_URL")

# create connection to postgres
engine = create_engine(DATABASE_URL)

# each request gets its own database session
SessionLocal = sessionmaker(bind=engine)

# base class for all our database models
Base = declarative_base()


def get_db():
    # opens a db session and closes it when done
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        