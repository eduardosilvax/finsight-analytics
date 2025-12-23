"""
FinSight Analytics - Domain Entities

Core domain models representing the business entities.
These are framework-agnostic and contain business logic.
"""
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, computed_field


class DocumentType(str, Enum):
    """Types of financial documents."""
    BANK_STATEMENT = "bank_statement"
    INCOME_PROOF = "income_proof"
    TAX_RETURN = "tax_return"
    INVOICE = "invoice"
    CONTRACT = "contract"
    ID_DOCUMENT = "id_document"
    OTHER = "other"


class TransactionType(str, Enum):
    """Types of financial transactions."""
    CREDIT = "credit"
    DEBIT = "debit"
    TRANSFER_IN = "transfer_in"
    TRANSFER_OUT = "transfer_out"
    PAYMENT = "payment"
    REFUND = "refund"


class CreditRiskLevel(str, Enum):
    """Credit risk classification levels."""
    VERY_LOW = "very_low"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"


class EntityBase(BaseModel):
    """Base entity with common fields."""
    id: UUID = Field(default_factory=uuid4)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        from_attributes = True


class Customer(EntityBase):
    """Customer entity representing a fintech user."""
    name: str
    email: str
    document_number: str  # CPF/CNPJ
    phone: str | None = None
    birth_date: datetime | None = None
    address: dict[str, Any] | None = None
    is_active: bool = True
    metadata: dict[str, Any] = Field(default_factory=dict)

    @computed_field
    @property
    def is_company(self) -> bool:
        """Check if customer is a company (CNPJ) based on document length."""
        return len(self.document_number.replace(".", "").replace("-", "").replace("/", "")) == 14


class Transaction(EntityBase):
    """Financial transaction entity."""
    customer_id: UUID
    type: TransactionType
    amount: Decimal
    currency: str = "BRL"
    description: str | None = None
    category: str | None = None
    merchant: str | None = None
    reference_id: str | None = None
    transaction_date: datetime
    metadata: dict[str, Any] = Field(default_factory=dict)

    @computed_field
    @property
    def is_income(self) -> bool:
        """Check if transaction is income."""
        return self.type in [TransactionType.CREDIT, TransactionType.TRANSFER_IN, TransactionType.REFUND]


class Document(EntityBase):
    """Financial document entity."""
    customer_id: UUID
    type: DocumentType
    filename: str
    file_path: str
    file_size: int
    mime_type: str
    status: str = "pending"  # pending, processing, processed, failed
    extracted_data: dict[str, Any] = Field(default_factory=dict)
    embedding_id: str | None = None  # ChromaDB reference
    metadata: dict[str, Any] = Field(default_factory=dict)


class CreditScore(EntityBase):
    """Credit score entity with scoring details."""
    customer_id: UUID
    score: int = Field(ge=0, le=1000)  # 0-1000 scale
    risk_level: CreditRiskLevel
    income_score: Decimal = Field(ge=0, le=100)
    payment_history_score: Decimal = Field(ge=0, le=100)
    debt_ratio_score: Decimal = Field(ge=0, le=100)
    document_score: Decimal = Field(ge=0, le=100)
    analysis_summary: str | None = None
    recommendations: list[str] = Field(default_factory=list)
    calculated_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: datetime | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)

    @computed_field
    @property
    def is_approved(self) -> bool:
        """Check if score indicates approval (>=600)."""
        return self.score >= 600

    @computed_field
    @property
    def score_category(self) -> str:
        """Categorize score into human-readable levels."""
        if self.score >= 800:
            return "Excelente"
        elif self.score >= 600:
            return "Bom"
        elif self.score >= 400:
            return "Regular"
        elif self.score >= 200:
            return "Ruim"
        else:
            return "Muito Ruim"


class DocumentChunk(BaseModel):
    """Represents a chunk of document for vector storage."""
    id: str = Field(default_factory=lambda: str(uuid4()))
    document_id: UUID
    content: str
    chunk_index: int
    metadata: dict[str, Any] = Field(default_factory=dict)
    embedding: list[float] | None = None
