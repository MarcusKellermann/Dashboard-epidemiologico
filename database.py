# database.py

from sqlalchemy import create_engine

DATABASE_URL = (
    "postgresql://postgres:marvin412@localhost/covid_db"
)

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)