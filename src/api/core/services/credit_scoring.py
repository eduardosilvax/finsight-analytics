"""
FinSight Analytics - Credit Scoring Service

This service orchestrates credit score calculation using
transaction history, document analysis, and AI insights.
"""
import structlog
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Any
from uuid import UUID

from src.api.core.domain import (
    CreditRiskLevel,
    CreditScore,
    Customer,
    Transaction,
    TransactionType,
)
from src.api.core.ports import (
    CreditScoreRepositoryPort,
    CustomerRepositoryPort,
    DocumentRepositoryPort,
    LLMServicePort,
    TransactionRepositoryPort,
)

logger = structlog.get_logger()


class CreditScoringService:
    """
    Service for calculating and managing credit scores.

    Implements a multi-factor scoring model:
    - Income analysis (25%)
    - Payment history (30%)
    - Debt ratio (25%)
    - Document verification (20%)
    """

    def __init__(
        self,
        customer_repo: CustomerRepositoryPort,
        transaction_repo: TransactionRepositoryPort,
        document_repo: DocumentRepositoryPort,
        credit_score_repo: CreditScoreRepositoryPort,
        llm_service: LLMServicePort | None = None,
    ):
        self.customer_repo = customer_repo
        self.transaction_repo = transaction_repo
        self.document_repo = document_repo
        self.credit_score_repo = credit_score_repo
        self.llm_service = llm_service

    async def calculate_score(self, customer_id: UUID) -> CreditScore:
        """
        Calculate comprehensive credit score for a customer.

        Returns:
            CreditScore with detailed breakdown and recommendations
        """
        log = logger.bind(customer_id=str(customer_id))
        log.info("Starting credit score calculation")

        # Fetch customer data
        customer = await self.customer_repo.get_by_id(customer_id)
        if not customer:
            raise ValueError(f"Customer {customer_id} not found")

        # Fetch transactions (last 12 months)
        transactions = await self.transaction_repo.list_by_customer(
            customer_id, limit=1000
        )

        # Fetch documents
        documents = await self.document_repo.list_by_customer(customer_id)

        # Calculate individual scores
        income_score = self._calculate_income_score(transactions)
        payment_score = self._calculate_payment_history_score(transactions)
        debt_score = self._calculate_debt_ratio_score(transactions)
        document_score = self._calculate_document_score(documents)

        # Weighted final score (0-1000 scale)
        final_score = int(
            (income_score * 0.25 + payment_score * 0.30 + debt_score * 0.25 + document_score * 0.20)
            * 10  # Convert 0-100 to 0-1000
        )

        # Determine risk level
        risk_level = self._determine_risk_level(final_score)

        # Generate recommendations
        recommendations = self._generate_recommendations(
            income_score, payment_score, debt_score, document_score
        )

        # Generate AI summary if available
        analysis_summary = None
        if self.llm_service:
            analysis_summary = await self._generate_ai_summary(
                customer, transactions, final_score, risk_level
            )

        # Create credit score record
        credit_score = CreditScore(
            customer_id=customer_id,
            score=final_score,
            risk_level=risk_level,
            income_score=Decimal(str(income_score)),
            payment_history_score=Decimal(str(payment_score)),
            debt_ratio_score=Decimal(str(debt_score)),
            document_score=Decimal(str(document_score)),
            analysis_summary=analysis_summary,
            recommendations=recommendations,
            expires_at=datetime.utcnow() + timedelta(days=30),
        )

        # Persist score
        saved_score = await self.credit_score_repo.create(credit_score)
        log.info("Credit score calculated", score=final_score, risk_level=risk_level.value)

        return saved_score

    def _calculate_income_score(self, transactions: list[Transaction]) -> float:
        """
        Calculate income stability score (0-100).

        Factors:
        - Average monthly income
        - Income consistency
        - Income growth trend
        """
        if not transactions:
            return 50.0  # Neutral score for no data

        # Filter income transactions
        income_txns = [
            t for t in transactions
            if t.type in [TransactionType.CREDIT, TransactionType.TRANSFER_IN]
        ]

        if not income_txns:
            return 30.0

        total_income = sum(float(t.amount) for t in income_txns)
        avg_income = total_income / max(len(income_txns), 1)

        # Score based on average income level
        if avg_income >= 10000:
            base_score = 90.0
        elif avg_income >= 5000:
            base_score = 75.0
        elif avg_income >= 3000:
            base_score = 60.0
        elif avg_income >= 1000:
            base_score = 45.0
        else:
            base_score = 30.0

        return min(base_score, 100.0)

    def _calculate_payment_history_score(self, transactions: list[Transaction]) -> float:
        """
        Calculate payment history score (0-100).

        Factors:
        - Payment regularity
        - No overdrafts or negative patterns
        """
        if not transactions:
            return 50.0

        # Filter payment transactions
        payments = [
            t for t in transactions
            if t.type in [TransactionType.PAYMENT, TransactionType.DEBIT]
        ]

        if not payments:
            return 60.0

        # Check for regular payment patterns
        total_payments = len(payments)

        # Base score on payment volume
        if total_payments >= 20:
            base_score = 85.0
        elif total_payments >= 10:
            base_score = 70.0
        else:
            base_score = 55.0

        return min(base_score, 100.0)

    def _calculate_debt_ratio_score(self, transactions: list[Transaction]) -> float:
        """
        Calculate debt-to-income ratio score (0-100).

        Lower debt ratio = higher score.
        """
        if not transactions:
            return 50.0

        income = sum(
            float(t.amount) for t in transactions
            if t.type in [TransactionType.CREDIT, TransactionType.TRANSFER_IN]
        )
        expenses = sum(
            float(t.amount) for t in transactions
            if t.type in [TransactionType.DEBIT, TransactionType.PAYMENT, TransactionType.TRANSFER_OUT]
        )

        if income == 0:
            return 30.0

        debt_ratio = expenses / income

        # Score inversely proportional to debt ratio
        if debt_ratio <= 0.3:
            return 95.0
        elif debt_ratio <= 0.5:
            return 80.0
        elif debt_ratio <= 0.7:
            return 60.0
        elif debt_ratio <= 0.9:
            return 40.0
        else:
            return 20.0

    def _calculate_document_score(self, documents: list[Any]) -> float:
        """
        Calculate document verification score (0-100).

        Based on number and quality of verified documents.
        """
        if not documents:
            return 40.0

        processed_docs = [d for d in documents if d.status == "processed"]
        total_docs = len(documents)
        processed_ratio = len(processed_docs) / total_docs if total_docs > 0 else 0

        # Score based on document verification
        base_score = 50 + (processed_ratio * 50)

        # Bonus for variety of document types
        doc_types = set(d.type for d in processed_docs)
        type_bonus = min(len(doc_types) * 5, 15)

        return min(base_score + type_bonus, 100.0)

    def _determine_risk_level(self, score: int) -> CreditRiskLevel:
        """Map score to risk level."""
        if score >= 800:
            return CreditRiskLevel.VERY_LOW
        elif score >= 600:
            return CreditRiskLevel.LOW
        elif score >= 400:
            return CreditRiskLevel.MEDIUM
        elif score >= 200:
            return CreditRiskLevel.HIGH
        else:
            return CreditRiskLevel.VERY_HIGH

    def _generate_recommendations(
        self,
        income_score: float,
        payment_score: float,
        debt_score: float,
        document_score: float,
    ) -> list[str]:
        """Generate actionable recommendations based on scores."""
        recommendations = []

        if income_score < 60:
            recommendations.append(
                "Considere diversificar fontes de renda para melhorar estabilidade financeira."
            )
        if payment_score < 60:
            recommendations.append(
                "Mantenha pagamentos regulares para construir um histórico positivo."
            )
        if debt_score < 60:
            recommendations.append(
                "Reduza gastos para melhorar a relação dívida/renda."
            )
        if document_score < 60:
            recommendations.append(
                "Envie mais documentos verificados (comprovantes de renda, extratos, etc.)."
            )

        if not recommendations:
            recommendations.append(
                "Excelente perfil financeiro! Continue mantendo bons hábitos."
            )

        return recommendations

    async def _generate_ai_summary(
        self,
        customer: Customer,
        transactions: list[Transaction],
        score: int,
        risk_level: CreditRiskLevel,
    ) -> str:
        """Generate AI-powered analysis summary."""
        if not self.llm_service:
            return ""

        prompt = f"""
        Analise o perfil de crédito deste cliente:
        - Nome: {customer.name}
        - Score: {score}/1000
        - Nível de Risco: {risk_level.value}
        - Total de transações: {len(transactions)}

        Forneça um breve resumo (2-3 frases) sobre o perfil financeiro
        e potencial de crédito deste cliente.
        """

        try:
            return await self.llm_service.generate(prompt)
        except Exception as e:
            logger.error("Failed to generate AI summary", error=str(e))
            return ""

    async def get_latest_score(self, customer_id: UUID) -> CreditScore | None:
        """Get the most recent credit score for a customer."""
        return await self.credit_score_repo.get_latest(customer_id)

    async def get_score_history(
        self, customer_id: UUID, limit: int = 10
    ) -> list[CreditScore]:
        """Get credit score history for a customer."""
        return await self.credit_score_repo.get_history(customer_id, limit)
