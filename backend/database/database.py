import os
from dotenv import load_dotenv

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import sessionmaker

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

# Development fallback: if no DATABASE_URL is provided, use a local SQLite file
if not DATABASE_URL:
    BASE_DIR = os.path.dirname(__file__)
    local_sqlite_path = os.path.join(BASE_DIR, "local_dev.db")
    DATABASE_URL = f"sqlite:///{local_sqlite_path}"
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True
    )

SessionLocal = sessionmaker(
    bind=engine,
    expire_on_commit=False
)


class Base(DeclarativeBase):
    pass