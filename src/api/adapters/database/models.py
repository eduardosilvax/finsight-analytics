"""
FinSight Analytics - SQLAlchemy Database Models

ORM models for PostgreSQL database tables.
Uses SQLAlchemy 2.0 declarative mapping style.
"""
from datetime import date, datetime
from decimal import Decimal
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID as PG_UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""

    type_annotation_map = {
        dict[str, Any]: JSONB,
        UUID: PG_UUID(as_uuid=True),
    }


class TimestampMixin:
    """Mixin for automatic timestamp fields."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class CustomerModel(TimestampMixin, Base):
    """
    Customer database model.

    Represents a fintech customer with personal and contact information.
    """

    __tablename__ = "customers"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    document_number: Mapped[str] = mapped_column(
        String(18),
        unique=True,
        nullable=False,
        comment="CPF (11 digits) or CNPJ (14 digits)",
    )
    phone: Mapped[str | None] = mapped_column(String(20))
    birth_date: Mapped[date | None] = mapped_column(Date)
    address: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    metadata: Mapped[dict[str, Any] | None] = mapped_column(JSONB)

    # Relationships
    transactions: Mapped[list["TransactionModel"]] = relationship(
        "TransactionModel",
        back_populates="customer",
        lazy="selectin",
    )
    documents: Mapped[list["DocumentModel"]] = relationship(
        "DocumentModel",
        back_populates="customer",
        lazy="selectin",
    )
    credit_scores: Mapped[list["CreditScoreModel"]] = relationship(
        "CreditScoreModel",
        back_populates="customer",
        lazy="selectin",
    )

    __table_args__ = (
        Index("idx_customers_email", "email"),
        Index("idx_customers_document", "document_number"),
        Index("idx_customers_active", "is_active"),
    )

    def __repr__(self) -> str:
        return f"<Customer(id={self.id}, name={self.name}, email={self.email})>"


class TransactionModel(TimestampMixin, Base):
    """
    Financial transaction model.

    Records all monetary movements for a customer.
    """

    __tablename__ = "transactions"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    customer_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("customers.id", ondelete="CASCADE"),
        nullable=False,
    )
    type: Mapped[str] = mapped_column(String(50), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="BRL", nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    category: Mapped[str | None] = mapped_column(String(100))
    merchant: Mapped[str | None] = mapped_column(String(255))
    reference_id: Mapped[str | None] = mapped_column(String(100))
    transaction_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    metadata: Mapped[dict[str, Any] | None] = mapped_column(JSONB)

    # Relationships
    customer: Mapped["CustomerModel"] = relationship(
        "CustomerModel",
        back_populates="transactions",
    )

    __table_args__ = (
        Index("idx_transactions_customer", "customer_id"),
        Index("idx_transactions_date", "transaction_date"),
        Index("idx_transactions_type", "type"),
    )

    def __repr__(self) -> str:
        return f"<Transaction(id={self.id}, type={self.type}, amount={self.amount})>"


class DocumentModel(TimestampMixin, Base):
    """
    Financial document model.

    Stores metadata about uploaded documents and their processing status.
    """

    __tablename__ = "documents"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    customer_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("customers.id", ondelete="CASCADE"),
        nullable=False,
    )
    type: Mapped[str] = mapped_column(String(50), nullable=False)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    file_size: Mapped[int] = mapped_column(nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="pending", nullable=False)
    extracted_data: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    embedding_id: Mapped[str | None] = mapped_column(String(100))
    metadata: Mapped[dict[str, Any] | None] = mapped_column(JSONB)

    # Relationships
    customer: Mapped["CustomerModel"] = relationship(
        "CustomerModel",
        back_populates="documents",
    )

    __table_args__ = (
        Index("idx_documents_customer", "customer_id"),
        Index("idx_documents_status", "status"),
        Index("idx_documents_type", "type"),
    )

    def __repr__(self) -> str:
        return f"<Document(id={self.id}, type={self.type}, status={self.status})>"


class CreditScoreModel(TimestampMixin, Base):
    """
    Credit score model.

    Stores calculated credit scores with component breakdowns.
    """

    __tablename__ = "credit_scores"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    customer_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("customers.id", ondelete="CASCADE"),
        nullable=False,
    )
    score: Mapped[int] = mapped_column(nullable=False)
    risk_level: Mapped[str] = mapped_column(String(20), nullable=False)
    income_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    payment_history_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    debt_ratio_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    document_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    analysis_summary: Mapped[str | None] = mapped_column(Text)
    recommendations: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    calculated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    metadata: Mapped[dict[str, Any] | None] = mapped_column(JSONB)

    # Relationships
    customer: Mapped["CustomerModel"] = relationship(
        "CustomerModel",
        back_populates="credit_scores",
    )

    __table_args__ = (
        Index("idx_credit_scores_customer", "customer_id"),
        Index("idx_credit_scores_calculated", "calculated_at"),
        Index("idx_credit_scores_risk", "risk_level"),
    )

    def __repr__(self) -> str:
        return f"<CreditScore(id={self.id}, score={self.score}, risk={self.risk_level})>"
