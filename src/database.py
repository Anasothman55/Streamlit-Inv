from typing import Generator
from sqlalchemy import create_engine, Connection, text
from sqlalchemy.orm import sessionmaker, Session, DeclarativeBase

POSTGRESQL_URL = "postgresql+psycopg://postgres:developserver@localhost:5432/steamlit_inv"


engine = create_engine(
  POSTGRESQL_URL,
  echo=False,
)


SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)

class Base(DeclarativeBase):
  pass



def get_db() -> Generator[Session, None, None]:
  db = SessionLocal()
  try:
    yield db
  finally:
    db.close()