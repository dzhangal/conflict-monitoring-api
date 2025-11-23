from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker


# ---------------------- DATABASE CONFIGURATION ---------------------- #

# SQLite database URL
DATABASE_URL = "sqlite:///./conflict_data.db"
# "sqlite:///" means file-based DB in local directory

# Create SQLAlchemy engine
# - connect_args={"check_same_thread": False} is required for SQLite with FastAPI
engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

# Create a configured "Session" class
# autocommit=False -> changes are only committed manually
# autoflush=False -> prevents automatic flush of changes before queries
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for SQLAlchemy models
# All models will inherit from this
Base = declarative_base()
