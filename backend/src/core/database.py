"""
Database session management and connection handling.
"""
from sqlmodel import create_engine, Session
from sqlalchemy.orm import sessionmaker
from typing import Generator
from src.config import settings

# Create database engine
engine = create_engine(
    settings.database_url,
    echo=settings.environment == "development",
    pool_pre_ping=True,  # Verify connections before using
    pool_size=10,
    max_overflow=20
)

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    class_=Session
)


def get_session() -> Generator[Session, None, None]:
    """
    Dependency function to get database session.

    Usage in FastAPI:
        @app.get("/items")
        def read_items(session: Session = Depends(get_session)):
            ...

    Yields:
        Session: Database session
    """
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def init_db() -> None:
    """
    Initialize database tables.
    This is called from main.py on application startup.
    """
    from src.core.models import SQLModel

    # Create all tables
    SQLModel.metadata.create_all(engine)
