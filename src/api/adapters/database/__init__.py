"""
FinSight Analytics - Database Adapters

SQLAlchemy-based database adapters implementing repository ports.
"""
from src.api.adapters.database.models import (
    Base,
    CustomerModel,
    CreditScoreModel,
    DocumentModel,
    TransactionModel,
)
from src.api.adapters.database.customer_repository import PostgresCustomerRepository

__all__ = [
    "Base",
    "CustomerModel",
    "CreditScoreModel",
    "DocumentModel",
    "TransactionModel",
    "PostgresCustomerRepository",
]
