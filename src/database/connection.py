from sqlalchemy import create_engine, URL
from src.config import DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD

DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME,
)

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)

from src.config import READONLY_DB_USER, READONLY_DB_PASSWORD

if not READONLY_DB_PASSWORD:
    raise ValueError("Read-only database password is missing.")

READONLY_DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=READONLY_DB_USER,
    password=READONLY_DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME,
)

readonly_engine = create_engine(
    READONLY_DATABASE_URL,
    pool_pre_ping=True,
)
