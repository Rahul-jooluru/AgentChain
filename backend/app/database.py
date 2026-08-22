from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings

# In demo mode use a lightweight SQLite file so Postgres isn't required for local runs.
if getattr(settings, "demo_mode", False):
    sqlite_url = "sqlite:///./demo.db"
    engine = create_engine(sqlite_url, connect_args={"check_same_thread": False})
else:
    engine = create_engine(settings.database_url, pool_pre_ping=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
