"""
FinSight Analytics - Credit Scoring Endpoints

API endpoints for credit score calculation and retrieval.
"""
from typing import Any
from uuid import UUID

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from src.api.core.domain import CreditRiskLevel

router = APIRouter(prefix="/credit-scores", tags=["credit-scores"])


# ===== Schemas =====


class CreditScoreResponse(BaseModel):
    """Credit score response schema."""
    id: UUID
    customer_id: UUID
    score: int = Field(..., ge=0, le=1000)
    risk_level: CreditRiskLevel
    score_category: str
    is_approved: bool
    income_score: float
    payment_history_score: float
    debt_ratio_score: float
    document_score: float
    analysis_summary: str | None
    recommendations: list[str]
    calculated_at: str
    expires_at: str | None

    class Config:
        from_attributes = True


class CreditScoreBreakdown(BaseModel):
    """Detailed score breakdown."""
    category: str
    score: float
    weight: float
    weighted_score: float
    description: str


class CreditScoreDetailResponse(BaseModel):
    """Detailed credit score with breakdown."""
    score: CreditScoreResponse
    breakdown: list[CreditScoreBreakdown]
    factors: dict[str, Any]


class ScoreHistoryResponse(BaseModel):
    """Credit score history response."""
    customer_id: UUID
    scores: list[CreditScoreResponse]
    trend: str  # "improving", "stable", "declining"


# ===== Endpoints =====


@router.post("/calculate/{customer_id}", response_model=CreditScoreResponse)
async def calculate_credit_score(customer_id: UUID):
    """
    Calculate credit score for a customer.

    This triggers a comprehensive analysis including:
    - Transaction history analysis
    - Document verification status
    - Income stability evaluation
    - Debt-to-income ratio calculation

    Returns the calculated score with detailed breakdown.
    """
    # Placeholder - would use CreditScoringService
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Customer {customer_id} not found",
    )


@router.get("/latest/{customer_id}", response_model=CreditScoreResponse)
async def get_latest_score(customer_id: UUID):
    """
    Get the most recent credit score for a customer.

    Returns 404 if no score exists.
    """
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"No credit score found for customer {customer_id}",
    )


@router.get("/history/{customer_id}", response_model=ScoreHistoryResponse)
async def get_score_history(customer_id: UUID, limit: int = 10):
    """
    Get credit score history for a customer.

    - **limit**: Number of historical scores to return (max 50)
    """
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Customer {customer_id} not found",
    )


@router.get("/detail/{score_id}", response_model=CreditScoreDetailResponse)
async def get_score_detail(score_id: UUID):
    """
    Get detailed breakdown of a specific credit score.

    Includes factor analysis and weighted contributions.
    """
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Credit score {score_id} not found",
    )
