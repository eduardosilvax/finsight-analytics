"""
FinSight Analytics - FastAPI Application

Main application entry point with lifespan management,
middleware configuration, and router registration.
"""
from contextlib import asynccontextmanager
from typing import AsyncGenerator

import structlog
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.api.config import settings
from src.api.entrypoints.rest import (
    credit_scores_router,
    customers_router,
    documents_router,
)

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer() if settings.is_production else structlog.dev.ConsoleRenderer(),
    ],
    wrapper_class=structlog.stdlib.BoundLogger,
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Application lifespan manager.

    Handles startup and shutdown events for:
    - Database connection pool
    - Redis connection
    - Kafka producers/consumers
    """
    logger.info(
        "Starting FinSight Analytics API",
        environment=settings.environment,
        debug=settings.debug,
    )

    # Startup: Initialize connections
    # TODO: Initialize database pool
    # TODO: Initialize Redis client
    # TODO: Initialize Kafka producer

    yield

    # Shutdown: Close connections
    logger.info("Shutting down FinSight Analytics API")
    # TODO: Close database pool
    # TODO: Close Redis client
    # TODO: Close Kafka producer


# Create FastAPI application
app = FastAPI(
    title="FinSight Analytics API",
    description="""
    Intelligent Credit Analysis & Financial Document Processing Platform

    ## Features
    - 👤 **Customer Management** - CRUD operations for customer data
    - 📄 **Document Processing** - Upload and analyze financial documents
    - 📊 **Credit Scoring** - AI-powered credit score calculation
    - 🔍 **Semantic Search** - Search documents using natural language

    ## Authentication
    All endpoints require JWT authentication (except /health).
    """,
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# ===== Middleware =====

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.debug else ["https://finsight.example.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all incoming requests."""
    log = logger.bind(
        method=request.method,
        path=request.url.path,
        client_ip=request.client.host if request.client else "unknown",
    )
    log.info("Request started")

    response = await call_next(request)

    log.info("Request completed", status_code=response.status_code)
    return response


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle uncaught exceptions."""
    logger.error(
        "Unhandled exception",
        path=request.url.path,
        error=str(exc),
        exc_info=True,
    )

    if settings.debug:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": str(exc), "type": type(exc).__name__},
        )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"},
    )


# ===== Routes =====

# Health check
@app.get("/health", tags=["health"])
async def health_check():
    """Health check endpoint for load balancers and monitoring."""
    return {
        "status": "healthy",
        "environment": settings.environment,
        "version": "0.1.0",
    }


# API v1 routers
app.include_router(customers_router, prefix=settings.api_prefix)
app.include_router(credit_scores_router, prefix=settings.api_prefix)
app.include_router(documents_router, prefix=settings.api_prefix)


# Root redirect
@app.get("/", include_in_schema=False)
async def root():
    """Redirect to API documentation."""
    return {"message": "Welcome to FinSight Analytics API", "docs": "/docs"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
        workers=settings.api_workers,
    )
