"""REST API entrypoints for FinSight Analytics."""
from src.api.entrypoints.rest.customers import router as customers_router
from src.api.entrypoints.rest.credit_scores import router as credit_scores_router
from src.api.entrypoints.rest.documents import router as documents_router

__all__ = ["customers_router", "credit_scores_router", "documents_router"]
