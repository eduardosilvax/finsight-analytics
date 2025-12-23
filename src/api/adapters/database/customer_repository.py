"""
FinSight Analytics - PostgreSQL Customer Repository

Implementation of the CustomerRepositoryPort using SQLAlchemy.
Follows the repository pattern for clean separation of concerns.
"""
from datetime import datetime
from typing import Sequence
from uuid import UUID

import structlog
from sqlalchemy import select, update, delete, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.api.core.domain import Customer
from src.api.core.ports import CustomerRepositoryPort
from src.api.adapters.database.models import CustomerModel

logger = structlog.get_logger()


class PostgresCustomerRepository(CustomerRepositoryPort):
    """
    PostgreSQL implementation of the Customer repository.

    Uses SQLAlchemy async session for database operations.
    All methods are transactional and handle their own error logging.
    """

    def __init__(self, session: AsyncSession) -> None:
        """
        Initialize repository with database session.

        Args:
            session: SQLAlchemy async session for database operations
        """
        self._session = session

    async def get_by_id(self, customer_id: UUID) -> Customer | None:
        """
        Retrieve a customer by their unique identifier.

        Args:
            customer_id: The customer's UUID

        Returns:
            Customer entity if found, None otherwise
        """
        logger.debug("Fetching customer by ID", customer_id=str(customer_id))

        stmt = select(CustomerModel).where(CustomerModel.id == customer_id)
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()

        if model is None:
            logger.debug("Customer not found", customer_id=str(customer_id))
            return None

        return self._to_entity(model)

    async def get_by_email(self, email: str) -> Customer | None:
        """
        Find a customer by their email address.

        Args:
            email: Customer's email (case-insensitive search)

        Returns:
            Customer entity if found, None otherwise
        """
        stmt = select(CustomerModel).where(
            func.lower(CustomerModel.email) == email.lower()
        )
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()

        return self._to_entity(model) if model else None

    async def get_by_document(self, document_number: str) -> Customer | None:
        """
        Find a customer by their CPF/CNPJ document number.

        Args:
            document_number: CPF (11 digits) or CNPJ (14 digits)

        Returns:
            Customer entity if found, None otherwise
        """
        # Normalize document (remove formatting)
        normalized = "".join(filter(str.isdigit, document_number))

        stmt = select(CustomerModel).where(
            CustomerModel.document_number == normalized
        )
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()

        return self._to_entity(model) if model else None

    async def list_all(
        self,
        skip: int = 0,
        limit: int = 100,
        active_only: bool = False,
    ) -> Sequence[Customer]:
        """
        List customers with pagination.

        Args:
            skip: Number of records to skip (offset)
            limit: Maximum number of records to return
            active_only: If True, only return active customers

        Returns:
            Sequence of Customer entities
        """
        stmt = select(CustomerModel).offset(skip).limit(limit)

        if active_only:
            stmt = stmt.where(CustomerModel.is_active == True)

        stmt = stmt.order_by(CustomerModel.created_at.desc())

        result = await self._session.execute(stmt)
        models = result.scalars().all()

        return [self._to_entity(m) for m in models]

    async def count(self, active_only: bool = False) -> int:
        """
        Count total number of customers.

        Args:
            active_only: If True, only count active customers

        Returns:
            Total count
        """
        stmt = select(func.count(CustomerModel.id))

        if active_only:
            stmt = stmt.where(CustomerModel.is_active == True)

        result = await self._session.execute(stmt)
        return result.scalar_one()

    async def save(self, customer: Customer) -> Customer:
        """
        Persist a new customer to the database.

        Args:
            customer: Customer entity to save

        Returns:
            Saved customer with generated ID

        Raises:
            IntegrityError: If email or document already exists
        """
        logger.info("Saving new customer", email=customer.email)

        model = self._to_model(customer)
        self._session.add(model)
        await self._session.flush()

        logger.info("Customer saved", customer_id=str(model.id))
        return self._to_entity(model)

    async def update(self, customer: Customer) -> Customer:
        """
        Update an existing customer.

        Args:
            customer: Customer entity with updated fields

        Returns:
            Updated customer entity

        Raises:
            ValueError: If customer doesn't exist
        """
        if customer.id is None:
            raise ValueError("Cannot update customer without ID")

        logger.info("Updating customer", customer_id=str(customer.id))

        stmt = (
            update(CustomerModel)
            .where(CustomerModel.id == customer.id)
            .values(
                name=customer.name,
                email=customer.email,
                phone=customer.phone,
                is_active=customer.is_active,
                metadata=customer.metadata,
                updated_at=datetime.utcnow(),
            )
            .returning(CustomerModel)
        )

        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()

        if model is None:
            raise ValueError(f"Customer {customer.id} not found")

        return self._to_entity(model)

    async def delete(self, customer_id: UUID) -> bool:
        """
        Delete a customer by ID.

        Args:
            customer_id: The customer's UUID

        Returns:
            True if deleted, False if not found
        """
        logger.warning("Deleting customer", customer_id=str(customer_id))

        stmt = delete(CustomerModel).where(CustomerModel.id == customer_id)
        result = await self._session.execute(stmt)

        return result.rowcount > 0

    @staticmethod
    def _to_entity(model: CustomerModel) -> Customer:
        """Convert SQLAlchemy model to domain entity."""
        return Customer(
            id=model.id,
            name=model.name,
            email=model.email,
            document_number=model.document_number,
            phone=model.phone,
            birth_date=model.birth_date,
            address=model.address,
            is_active=model.is_active,
            metadata=model.metadata,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    @staticmethod
    def _to_model(entity: Customer) -> CustomerModel:
        """Convert domain entity to SQLAlchemy model."""
        return CustomerModel(
            id=entity.id,
            name=entity.name,
            email=entity.email,
            document_number=entity.document_number,
            phone=entity.phone,
            birth_date=entity.birth_date,
            address=entity.address,
            is_active=entity.is_active,
            metadata=entity.metadata,
        )
