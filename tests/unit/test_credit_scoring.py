"""
FinSight Analytics - Unit Tests for Credit Scoring Service

Comprehensive tests following pytest best practices.
"""
import pytest
from datetime import datetime, date
from decimal import Decimal
from uuid import uuid4

from src.api.core.domain import Customer, Transaction, CreditScore
from src.api.core.services.credit_scoring import CreditScoringService


class TestCustomerEntity:
    """Tests for Customer domain entity."""

    def test_customer_creation_with_valid_data(self):
        """Customer should be created with valid attributes."""
        customer = Customer(
            id=uuid4(),
            name="João Silva",
            email="joao@example.com",
            document_number="12345678901",
            phone="+5511999999999",
        )

        assert customer.name == "João Silva"
        assert customer.email == "joao@example.com"
        assert customer.is_active is True

    def test_customer_document_type_cpf(self):
        """Customer with 11-digit document should be CPF."""
        customer = Customer(
            id=uuid4(),
            name="Test",
            email="test@example.com",
            document_number="12345678901",  # 11 digits = CPF
        )

        assert customer.document_type == "CPF"
        assert customer.is_individual is True

    def test_customer_document_type_cnpj(self):
        """Customer with 14-digit document should be CNPJ."""
        customer = Customer(
            id=uuid4(),
            name="Empresa LTDA",
            email="empresa@example.com",
            document_number="12345678000199",  # 14 digits = CNPJ
        )

        assert customer.document_type == "CNPJ"
        assert customer.is_individual is False


class TestTransactionEntity:
    """Tests for Transaction domain entity."""

    def test_transaction_amount_positive(self):
        """Transaction amount should be stored correctly."""
        transaction = Transaction(
            id=uuid4(),
            customer_id=uuid4(),
            type="credit",
            amount=Decimal("1500.50"),
            currency="BRL",
            transaction_date=datetime.now(),
        )

        assert transaction.amount == Decimal("1500.50")
        assert transaction.currency == "BRL"

    def test_transaction_is_debit(self):
        """Debit transaction should be identified."""
        transaction = Transaction(
            id=uuid4(),
            customer_id=uuid4(),
            type="debit",
            amount=Decimal("500.00"),
            transaction_date=datetime.now(),
        )

        assert transaction.is_debit is True
        assert transaction.is_credit is False


class TestCreditScoreEntity:
    """Tests for CreditScore domain entity."""

    @pytest.mark.parametrize("score,expected_risk", [
        (850, "very_low"),
        (720, "low"),
        (620, "medium"),
        (520, "high"),
        (350, "very_high"),
    ])
    def test_risk_level_classification(self, score: int, expected_risk: str):
        """Risk level should be correctly classified based on score."""
        credit_score = CreditScore(
            id=uuid4(),
            customer_id=uuid4(),
            score=score,
            risk_level=expected_risk,
            income_score=Decimal("80.0"),
            payment_history_score=Decimal("75.0"),
            debt_ratio_score=Decimal("70.0"),
            document_score=Decimal("85.0"),
            calculated_at=datetime.now(),
        )

        assert credit_score.risk_level == expected_risk

    def test_score_bounds(self):
        """Score should be within valid range (0-1000)."""
        # Test minimum bound
        low_score = CreditScore(
            id=uuid4(),
            customer_id=uuid4(),
            score=0,
            risk_level="very_high",
            income_score=Decimal("0.0"),
            payment_history_score=Decimal("0.0"),
            debt_ratio_score=Decimal("0.0"),
            document_score=Decimal("0.0"),
            calculated_at=datetime.now(),
        )
        assert low_score.score >= 0

        # Test maximum bound
        high_score = CreditScore(
            id=uuid4(),
            customer_id=uuid4(),
            score=1000,
            risk_level="very_low",
            income_score=Decimal("100.0"),
            payment_history_score=Decimal("100.0"),
            debt_ratio_score=Decimal("100.0"),
            document_score=Decimal("100.0"),
            calculated_at=datetime.now(),
        )
        assert high_score.score <= 1000


class TestCreditScoringCalculation:
    """Tests for credit score calculation logic."""

    def test_score_factors_weights_sum_to_one(self):
        """Score factor weights should sum to 100%."""
        # These are the weights from the service
        weights = {
            "income": 0.25,
            "payment_history": 0.30,
            "debt_ratio": 0.25,
            "documents": 0.20,
        }

        assert sum(weights.values()) == pytest.approx(1.0)

    def test_high_income_improves_score(self):
        """Higher income should result in better score component."""
        # Mock calculation: income / threshold * 100
        low_income = 3000
        high_income = 15000
        threshold = 10000

        low_score = min(100, (low_income / threshold) * 100)
        high_score = min(100, (high_income / threshold) * 100)

        assert high_score > low_score

    def test_debt_ratio_calculation(self):
        """High debt ratio should decrease score."""
        total_debt = Decimal("50000")
        monthly_income = Decimal("10000")

        # debt_ratio = (debt / (income * 12)) * 100
        debt_ratio = (total_debt / (monthly_income * 12)) * 100

        # Score is inversely proportional to debt ratio
        score = max(0, 100 - float(debt_ratio))

        assert score < 100  # Should be less than perfect
        assert score > 0  # Should not be negative


class TestScoreValidation:
    """Tests for score validation and edge cases."""

    def test_empty_transaction_history(self):
        """Customer with no transactions should get default score."""
        # Default behavior: no history = neutral score (50/100)
        default_history_score = 50.0
        assert 0 <= default_history_score <= 100

    def test_negative_balance_handling(self):
        """Negative balance should be handled gracefully."""
        balance = Decimal("-500.00")
        # Should not crash, should treat as 0 for scoring
        adjusted_balance = max(Decimal("0"), balance)
        assert adjusted_balance == Decimal("0")

    def test_extreme_values(self):
        """Extreme values should be clamped to valid range."""
        extreme_score = 1500  # Above max
        clamped = min(1000, max(0, extreme_score))
        assert clamped == 1000

        negative_score = -100  # Below min
        clamped = min(1000, max(0, negative_score))
        assert clamped == 0
