"""
FinSight Analytics - REST API Routes

Customer endpoints for CRUD operations.
"""
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, EmailStr, Field

from src.api.core.domain import Customer

router = APIRouter(prefix="/customers", tags=["customers"])


# ===== Request/Response Schemas =====


class CustomerCreate(BaseModel):
    """Schema for creating a customer."""
    name: str = Field(..., min_length=2, max_length=255)
    email: EmailStr
    document_number: str = Field(..., min_length=11, max_length=18)
    phone: str | None = None
    address: dict[str, Any] | None = None


class CustomerUpdate(BaseModel):
    """Schema for updating a customer."""
    name: str | None = Field(None, min_length=2, max_length=255)
    email: EmailStr | None = None
    phone: str | None = None
    address: dict[str, Any] | None = None


class CustomerResponse(BaseModel):
    """Customer response schema."""
    id: UUID
    name: str
    email: str
    document_number: str
    phone: str | None
    is_active: bool
    is_company: bool

    class Config:
        from_attributes = True


class CustomerListResponse(BaseModel):
    """Paginated customer list response."""
    items: list[CustomerResponse]
    total: int
    offset: int
    limit: int


# ===== Placeholder for dependency injection =====
# In production, use proper DI with repository instances


async def get_customer_repo():
    """Placeholder for customer repository dependency."""
    # TODO: Return actual repository instance
    return None


# ===== Endpoints =====


@router.get("", response_model=CustomerListResponse)
async def list_customers(
    offset: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    is_active: bool | None = None,
):
    """
    List customers with pagination.

    - **offset**: Number of records to skip
    - **limit**: Maximum number of records to return
    - **is_active**: Filter by active status
    """
    # Placeholder response
    return CustomerListResponse(items=[], total=0, offset=offset, limit=limit)


@router.get("/{customer_id}", response_model=CustomerResponse)
async def get_customer(customer_id: UUID):
    """
    Get customer by ID.

    - **customer_id**: Unique customer identifier
    """
    # Placeholder - would fetch from repository
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Customer {customer_id} not found",
    )


@router.post("", response_model=CustomerResponse, status_code=status.HTTP_201_CREATED)
async def create_customer(customer_data: CustomerCreate):
    """
    Create a new customer.

    Returns the created customer with assigned ID.
    """
    # Placeholder - would create via repository
    customer = Customer(
        name=customer_data.name,
        email=customer_data.email,
        document_number=customer_data.document_number,
        phone=customer_data.phone,
        address=customer_data.address,
    )
    return CustomerResponse(
        id=customer.id,
        name=customer.name,
        email=customer.email,
        document_number=customer.document_number,
        phone=customer.phone,
        is_active=customer.is_active,
        is_company=customer.is_company,
    )


@router.put("/{customer_id}", response_model=CustomerResponse)
async def update_customer(customer_id: UUID, customer_data: CustomerUpdate):
    """
    Update an existing customer.

    - **customer_id**: Customer to update
    """
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Customer {customer_id} not found",
    )


@router.delete("/{customer_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_customer(customer_id: UUID):
    """
    Delete a customer.

    Soft delete - marks as inactive.
    """
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Customer {customer_id} not found",
    )
