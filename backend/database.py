# backend/app/database.py

from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv
from pathlib import Path
from sqlalchemy.orm import DeclarativeBase 

env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)

# URL подключения (асинхронный!)
DB_PASS = os.getenv("POSTGRES_PASSWORD")
POSTGRES_USER = os.getenv("POSTGRES_USER")
DB_NAME = os.getenv("POSTGRES_DB")
DATABASE_URL = f"postgresql+asyncpg://{POSTGRES_USER}:{DB_PASS}@db:5432/{DB_NAME}"

class Base(DeclarativeBase):
    pass

# Асинхронный движок
engine = create_async_engine(DATABASE_URL, echo=True, future=True)

# Фабрика сессий
async_session = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

# Dependency для FastAPI
async def get_db():
    async with async_session() as session:
        yield session