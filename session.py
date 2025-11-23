import uuid
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    create_async_engine,
    async_sessionmaker,
)
from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, String, JSON
from sqlalchemy.dialects.postgresql import UUID

from settings import settings

engine = create_async_engine(
        settings.POSTGRES_URL,
        pool_recycle=1800,
        pool_pre_ping=True
    )


async_session_factory = async_sessionmaker(
    bind=engine,
    expire_on_commit=False,
    class_=AsyncSession,
)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Get database session.
    This can be used for dependency injection.

    Returns:
        The database session.

    FastAPI example:
    >>> @app.get("/items/")
    ... async def get_items(db: AsyncSession = Depends(get_session)):
    ...     result = await db.execute(select(Item).limit(10))
    ...     return result.scalars().all()
    """
    async with async_session_factory() as session:
        yield session

Base = declarative_base()


class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    invoice_number = Column(String(256), default=lambda: str(uuid.uuid4()), index=True)
    data = Column(JSON)
