"""Core module for FinSight Analytics API."""
from src.api.core.domain import (
    CreditRiskLevel,
    CreditScore,
    Customer,
    Document,
    DocumentChunk,
    DocumentType,
    EntityBase,
    Transaction,
    TransactionType,
)
from src.api.core.services import CreditScoringService, DocumentProcessingService

__all__ = [
    # Entities
    "EntityBase",
    "Customer",
    "Transaction",
    "Document",
    "CreditScore",
    "DocumentChunk",
    # Enums
    "DocumentType",
    "TransactionType",
    "CreditRiskLevel",
    # Services
    "CreditScoringService",
    "DocumentProcessingService",
]
