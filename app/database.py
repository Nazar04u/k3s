"""
Database configuration and session management for both PostgreSQL and MonetDB.
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from contextlib import contextmanager
from .models import Base
import pymonetdb
from dotenv import load_dotenv

load_dotenv()


# PostgreSQL (default) database
POSTGRES_DB = os.getenv("POSTGRES_DB", "k3s_db")
POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "postgres")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")

# MonetDB database
MONET_DB_NAME = os.getenv("MONET_DB_NAME", "monet_db")
MONET_DB_USER = os.getenv("MONET_DB_USER", POSTGRES_USER)
MONET_DB_PASSWORD = os.getenv("MONET_DB_PASSWORD", POSTGRES_PASSWORD)
MONET_DB_HOST = os.getenv("MONET_DB_HOST", POSTGRES_HOST)
MONET_DB_PORT = os.getenv("MONET_DB_PORT", POSTGRES_PORT)

# Create engines
postgres_engine = create_engine(
    f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}",
    pool_pre_ping=True,
    echo=False,
)

monet_conn = pymonetdb.connect(
    database=MONET_DB_NAME,
    hostname=MONET_DB_HOST,
    port=MONET_DB_PORT,
    user=MONET_DB_USER,
    password=MONET_DB_PASSWORD,
)

monet_engine = monet_conn.cursor()

# Create session factories
PostgresSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=postgres_engine)


def init_databases():
    """Create all tables in both databases."""
    Base.metadata.create_all(bind=postgres_engine)


@contextmanager
def get_postgres_session():
    """Context manager for PostgreSQL session."""
    session = PostgresSessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


