import os
from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase

dotenv_path = os.path.join(os.path.dirname(__file__), "env.back")
load_dotenv(dotenv_path=dotenv_path)

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://project_t_user:secret@db:5432/project_t_db")

# 1. Движок для связи с БД
engine = create_async_engine(DATABASE_URL, echo=True)

# 2. Фабрика сессий
async_session = async_sessionmaker(
    engine, 
    class_=AsyncSession, 
    expire_on_commit=False
)

# 3. Базовый класс для моделей
class Base(DeclarativeBase):
    pass

# 4. Та самая зависимость (Dependency Injection)
async def get_db():
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
