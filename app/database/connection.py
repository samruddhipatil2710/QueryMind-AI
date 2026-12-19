
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings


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


def test_db_connection():

    try:
        with engine.connect() as connection:

            result = connection.execute(text("SELECT 1"))

            return result.scalar_one() == 1

    except SQLAlchemyError as error:

        print(f"Database connection failed: {error}")

        return False
