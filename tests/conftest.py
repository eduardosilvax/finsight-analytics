"""
FinSight Analytics - Pytest Configuration

Shared fixtures and configuration for all tests.
"""
import pytest
from datetime import datetime, date
from decimal import Decimal
from uuid import uuid4

from src.api.core.domain import Customer, Transaction, Document, CreditScore


@pytest.fixture
def sample_customer_id():
    """Generate a sample customer UUID."""
    return uuid4()


@pytest.fixture
def sample_customer(sample_customer_id) -> Customer:
    """Create a sample customer entity for testing."""
    return Customer(
        id=sample_customer_id,
        name="João da Silva",
        email="joao.silva@example.com",
        document_number="12345678901",
        phone="+5511999998888",
        birth_date=date(1990, 5, 15),
        address={
            "street": "Rua das Flores",
            "number": "123",
            "city": "São Paulo",
            "state": "SP",
            "zipcode": "01234-567",
        },
        is_active=True,
        created_at=datetime.utcnow(),
    )


@pytest.fixture
def sample_transactions(sample_customer_id) -> list[Transaction]:
    """Create sample transactions for testing."""
    base_date = datetime(2024, 1, 1, 10, 0, 0)
    
    return [
        Transaction(
            id=uuid4(),
            customer_id=sample_customer_id,
            type="credit",
            amount=Decimal("8500.00"),
            currency="BRL",
            description="Salário",
            category="income",
            transaction_date=base_date,
        ),
        Transaction(
            id=uuid4(),
            customer_id=sample_customer_id,
            type="debit",
            amount=Decimal("1500.00"),
            currency="BRL",
            description="Aluguel",
            category="housing",
            transaction_date=base_date,
        ),
        Transaction(
            id=uuid4(),
            customer_id=sample_customer_id,
            type="debit",
            amount=Decimal("500.00"),
            currency="BRL",
            description="Supermercado",
            category="groceries",
            transaction_date=base_date,
        ),
    ]


@pytest.fixture
def sample_document(sample_customer_id) -> Document:
    """Create a sample document for testing."""
    return Document(
        id=uuid4(),
        customer_id=sample_customer_id,
        type="BANK_STATEMENT",
        filename="extrato_janeiro_2024.pdf",
        file_path="customers/123/abc12345_extrato_janeiro_2024.pdf",
        file_size=1024 * 500,  # 500 KB
        mime_type="application/pdf",
        status="processed",
        created_at=datetime.utcnow(),
    )


@pytest.fixture
def sample_credit_score(sample_customer_id) -> CreditScore:
    """Create a sample credit score for testing."""
    return CreditScore(
        id=uuid4(),
        customer_id=sample_customer_id,
        score=720,
        risk_level="low",
        income_score=Decimal("82.5"),
        payment_history_score=Decimal("78.0"),
        debt_ratio_score=Decimal("85.2"),
        document_score=Decimal("90.0"),
        analysis_summary="Cliente com bom histórico de crédito e renda estável.",
        recommendations=["Manter pagamentos em dia", "Considerar aumento de limite"],
        calculated_at=datetime.utcnow(),
    )


@pytest.fixture
def high_risk_customer() -> Customer:
    """Create a high-risk customer for testing edge cases."""
    return Customer(
        id=uuid4(),
        name="Cliente de Alto Risco",
        email="highrisk@example.com",
        document_number="98765432100",
        is_active=True,
        metadata={"risk_flag": True, "reason": "multiple_defaults"},
    )


# ===== Async Fixtures =====

@pytest.fixture
def anyio_backend():
    """Backend for async tests."""
    return "asyncio"


# ===== Configuration =====

def pytest_configure(config):
    """Configure pytest markers."""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "e2e: marks tests as end-to-end tests"
    )
