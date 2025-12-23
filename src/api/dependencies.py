"""
FinSight Analytics - Dependency Injection

FastAPI dependency injection for services and repositories.
Follows the Dependency Inversion principle for testability.
"""
from typing import Annotated, AsyncGenerator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.adapters.database.session import async_session_factory
from src.api.adapters.database import PostgresCustomerRepository
from src.api.core.ports import CustomerRepositoryPort


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency for database session.

    Provides a transactional database session that auto-commits
    on success or rolls back on error.

    Yields:
        AsyncSession: Database session
    """
    session = async_session_factory()
    try:
        yield session
        await session.commit()
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()


# Type alias for cleaner dependency injection
DbSession = Annotated[AsyncSession, Depends(get_db_session)]


def get_customer_repository(
    session: DbSession,
) -> CustomerRepositoryPort:
    """
    Factory for customer repository.

    Args:
        session: Database session from DI

    Returns:
        CustomerRepositoryPort implementation
    """
    return PostgresCustomerRepository(session)


# Type aliases for service dependencies
CustomerRepo = Annotated[CustomerRepositoryPort, Depends(get_customer_repository)]
