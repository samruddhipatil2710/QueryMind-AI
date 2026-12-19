
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings


# Main application database connection
database_url = URL.create(
    drivername="postgresql+psycopg",
    username=settings.DB_USER,
    password=settings.DB_PASSWORD,
    host=settings.DB_HOST,
    port=settings.DB_PORT,
    database=settings.DB_NAME,
)

engine = create_engine(
    database_url,
    pool_pre_ping=True,
    echo=settings.DEBUG
)


# Read-only database connection for AI-generated SQL
readonly_database_url = URL.create(
    drivername="postgresql+psycopg",
    username=settings.READONLY_DB_USER,
    password=settings.READONLY_DB_PASSWORD,
    host=settings.DB_HOST,
    port=settings.DB_PORT,
    database=settings.DB_NAME,
)

readonly_engine = create_engine(
    readonly_database_url,
    pool_pre_ping=True,
    echo=settings.DEBUG,
    connect_args={
        "options": (
            "-c default_transaction_read_only=on "
            "-c statement_timeout=10000 "
            "-c idle_in_transaction_session_timeout=15000"
        )
    }
)


def test_db_connection():
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            return result.scalar_one() == 1

    except SQLAlchemyError as error:
        print(f"Database connection failed: {error}")
        return False


def test_readonly_db_connection():
    try:
        with readonly_engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            return result.scalar_one() == 1

    except SQLAlchemyError as error:
        print(f"Read-only database connection failed: {error}")
        return False

