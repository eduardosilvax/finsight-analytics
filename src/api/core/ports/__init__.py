"""
FinSight Analytics - Port Interfaces (Hexagonal Architecture)

These are abstract interfaces that define how the core domain
interacts with external systems. Implementations are in adapters/.
"""
from abc import ABC, abstractmethod
from typing import Any
from uuid import UUID

from src.api.core.domain import CreditScore, Customer, Document, Transaction


class CustomerRepositoryPort(ABC):
    """Port for customer data persistence."""

    @abstractmethod
    async def get_by_id(self, customer_id: UUID) -> Customer | None:
        """Get customer by ID."""
        ...

    @abstractmethod
    async def get_by_document_number(self, document_number: str) -> Customer | None:
        """Get customer by CPF/CNPJ."""
        ...

    @abstractmethod
    async def create(self, customer: Customer) -> Customer:
        """Create new customer."""
        ...

    @abstractmethod
    async def update(self, customer: Customer) -> Customer:
        """Update existing customer."""
        ...

    @abstractmethod
    async def delete(self, customer_id: UUID) -> bool:
        """Delete customer by ID."""
        ...

    @abstractmethod
    async def list(
        self, offset: int = 0, limit: int = 100, filters: dict[str, Any] | None = None
    ) -> list[Customer]:
        """List customers with pagination and filters."""
        ...


class TransactionRepositoryPort(ABC):
    """Port for transaction data persistence."""

    @abstractmethod
    async def get_by_id(self, transaction_id: UUID) -> Transaction | None:
        """Get transaction by ID."""
        ...

    @abstractmethod
    async def create(self, transaction: Transaction) -> Transaction:
        """Create new transaction."""
        ...

    @abstractmethod
    async def list_by_customer(
        self,
        customer_id: UUID,
        offset: int = 0,
        limit: int = 100,
    ) -> list[Transaction]:
        """List transactions for a customer."""
        ...

    @abstractmethod
    async def get_customer_summary(
        self, customer_id: UUID
    ) -> dict[str, Any]:
        """Get transaction summary metrics for a customer."""
        ...


class DocumentRepositoryPort(ABC):
    """Port for document data persistence."""

    @abstractmethod
    async def get_by_id(self, document_id: UUID) -> Document | None:
        """Get document by ID."""
        ...

    @abstractmethod
    async def create(self, document: Document) -> Document:
        """Create new document record."""
        ...

    @abstractmethod
    async def update(self, document: Document) -> Document:
        """Update document record."""
        ...

    @abstractmethod
    async def list_by_customer(self, customer_id: UUID) -> list[Document]:
        """List documents for a customer."""
        ...


class CreditScoreRepositoryPort(ABC):
    """Port for credit score data persistence."""

    @abstractmethod
    async def get_latest(self, customer_id: UUID) -> CreditScore | None:
        """Get latest credit score for a customer."""
        ...

    @abstractmethod
    async def create(self, score: CreditScore) -> CreditScore:
        """Create new credit score record."""
        ...

    @abstractmethod
    async def get_history(
        self, customer_id: UUID, limit: int = 10
    ) -> list[CreditScore]:
        """Get credit score history for a customer."""
        ...


class DocumentStoragePort(ABC):
    """Port for file storage (MinIO/S3)."""

    @abstractmethod
    async def upload(
        self, file_content: bytes, filename: str, content_type: str
    ) -> str:
        """Upload file and return storage path."""
        ...

    @abstractmethod
    async def download(self, file_path: str) -> bytes:
        """Download file content."""
        ...

    @abstractmethod
    async def delete(self, file_path: str) -> bool:
        """Delete file from storage."""
        ...

    @abstractmethod
    async def get_url(self, file_path: str, expires: int = 3600) -> str:
        """Get presigned URL for file access."""
        ...


class VectorStorePort(ABC):
    """Port for vector database operations (ChromaDB)."""

    @abstractmethod
    async def add_documents(
        self, documents: list[dict[str, Any]], embeddings: list[list[float]]
    ) -> list[str]:
        """Add documents with embeddings, return IDs."""
        ...

    @abstractmethod
    async def search(
        self, query_embedding: list[float], top_k: int = 5
    ) -> list[dict[str, Any]]:
        """Search similar documents by embedding."""
        ...

    @abstractmethod
    async def delete(self, ids: list[str]) -> bool:
        """Delete documents by IDs."""
        ...


class EventPublisherPort(ABC):
    """Port for event publishing (Kafka)."""

    @abstractmethod
    async def publish(self, topic: str, event: dict[str, Any]) -> None:
        """Publish event to topic."""
        ...


class EmbeddingServicePort(ABC):
    """Port for text embedding generation."""

    @abstractmethod
    async def embed_text(self, text: str) -> list[float]:
        """Generate embedding for text."""
        ...

    @abstractmethod
    async def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for multiple texts."""
        ...


class LLMServicePort(ABC):
    """Port for LLM interactions."""

    @abstractmethod
    async def generate(
        self, prompt: str, system_prompt: str | None = None, **kwargs: Any
    ) -> str:
        """Generate text response from LLM."""
        ...

    @abstractmethod
    async def generate_structured(
        self, prompt: str, output_schema: type, **kwargs: Any
    ) -> Any:
        """Generate structured output from LLM."""
        ...
