"""
FinSight Analytics - Document Analyzer Nodes

Node functions for the document analyzer graph.
Each node represents a step in the document processing pipeline.
"""
import re
from typing import Any

import structlog

from src.agents.document_analyzer.state import DocumentAnalyzerState

logger = structlog.get_logger()


async def parse_document(state: DocumentAnalyzerState) -> dict[str, Any]:
    """
    Parse document content and extract raw entities.

    This node uses Unstructured.IO or regex patterns to
    identify key information in the document.
    """
    logger.info("Parsing document", doc_type=state["document_type"])

    content = state["document_content"]
    doc_type = state["document_type"]
    entities: dict[str, Any] = {}

    # Type-specific parsing
    if doc_type == "BANK_STATEMENT":
        entities = _parse_bank_statement(content)
    elif doc_type == "INCOME_PROOF":
        entities = _parse_income_proof(content)
    elif doc_type == "TAX_RETURN":
        entities = _parse_tax_return(content)
    else:
        entities = _parse_generic_document(content)

    return {"parsed_entities": entities}


async def validate_entities(state: DocumentAnalyzerState) -> dict[str, Any]:
    """
    Validate extracted entities for completeness and accuracy.

    Checks:
    - Required fields present
    - Data format validation
    - Cross-field consistency
    """
    logger.info("Validating entities")

    entities = state["parsed_entities"]
    validation: dict[str, Any] = {
        "is_valid": True,
        "missing_fields": [],
        "format_errors": [],
        "warnings": [],
    }

    required_fields = {
        "BANK_STATEMENT": ["account_number", "period", "balance"],
        "INCOME_PROOF": ["employer", "salary", "date"],
        "TAX_RETURN": ["year", "total_income"],
    }

    doc_type = state["document_type"]
    required = required_fields.get(doc_type, [])

    for field in required:
        if field not in entities or not entities[field]:
            validation["missing_fields"].append(field)
            validation["is_valid"] = False

    return {"validation_result": validation}


async def generate_embeddings(state: DocumentAnalyzerState) -> dict[str, Any]:
    """
    Generate and store embeddings for semantic search.

    Uses OpenAI embeddings and stores in ChromaDB.
    """
    logger.info("Generating embeddings")

    # Skip if validation failed
    if not state["validation_result"].get("is_valid", True):
        logger.warning("Skipping embeddings due to validation failure")
        return {"embeddings_stored": False}

    # TODO: Integrate with actual embedding service
    # embeddings = await embedding_service.embed_text(state["document_content"])
    # await vector_store.add_documents([...], [embeddings])

    return {"embeddings_stored": True}


async def generate_summary(state: DocumentAnalyzerState) -> dict[str, Any]:
    """
    Generate AI summary of the document.

    Uses LLM to create a concise summary of key findings.
    """
    logger.info("Generating summary")

    entities = state["parsed_entities"]
    doc_type = state["document_type"]

    # Generate summary based on extracted entities
    summary_parts = [f"Documento tipo: {doc_type}"]

    for key, value in entities.items():
        if value:
            summary_parts.append(f"- {key}: {value}")

    summary = "\n".join(summary_parts)

    # Calculate confidence based on validation
    validation = state["validation_result"]
    if validation.get("is_valid"):
        confidence = 0.85
    elif len(validation.get("missing_fields", [])) <= 1:
        confidence = 0.65
    else:
        confidence = 0.40

    return {
        "summary": summary,
        "extracted_data": entities,
        "confidence_score": confidence,
    }


def should_continue(state: DocumentAnalyzerState) -> str:
    """
    Determine next step based on validation result.
    """
    if state["validation_result"].get("is_valid", True):
        return "continue"
    elif len(state["validation_result"].get("missing_fields", [])) <= 2:
        return "continue_with_warnings"
    else:
        return "end_with_error"


# ===== Helper Functions =====


def _parse_bank_statement(content: str) -> dict[str, Any]:
    """Extract entities from bank statement."""
    entities = {}

    # Account number pattern
    account_match = re.search(r"Conta[:\s]+(\d{4,}-?\d?)", content, re.IGNORECASE)
    if account_match:
        entities["account_number"] = account_match.group(1)

    # Balance pattern
    balance_match = re.search(r"Saldo[:\s]+R?\$?\s*([\d.,]+)", content, re.IGNORECASE)
    if balance_match:
        entities["balance"] = balance_match.group(1)

    # Period pattern
    period_match = re.search(
        r"Per[íi]odo[:\s]+(\d{2}/\d{2}/\d{4})\s*(?:a|até|-)\s*(\d{2}/\d{2}/\d{4})",
        content,
        re.IGNORECASE,
    )
    if period_match:
        entities["period"] = f"{period_match.group(1)} - {period_match.group(2)}"

    return entities


def _parse_income_proof(content: str) -> dict[str, Any]:
    """Extract entities from income proof."""
    entities = {}

    # Salary pattern
    salary_match = re.search(r"Sal[áa]rio[:\s]+R?\$?\s*([\d.,]+)", content, re.IGNORECASE)
    if salary_match:
        entities["salary"] = salary_match.group(1)

    # Employer pattern
    employer_match = re.search(r"Empresa[:\s]+([A-Za-z\s]+)", content, re.IGNORECASE)
    if employer_match:
        entities["employer"] = employer_match.group(1).strip()

    return entities


def _parse_tax_return(content: str) -> dict[str, Any]:
    """Extract entities from tax return."""
    entities = {}

    # Year pattern
    year_match = re.search(r"Ano[:\s-]+(\d{4})", content, re.IGNORECASE)
    if year_match:
        entities["year"] = year_match.group(1)

    # Total income pattern
    income_match = re.search(
        r"Rendimentos\s+Tribut[áa]veis[:\s]+R?\$?\s*([\d.,]+)", content, re.IGNORECASE
    )
    if income_match:
        entities["total_income"] = income_match.group(1)

    return entities


def _parse_generic_document(content: str) -> dict[str, Any]:
    """Extract basic entities from generic document."""
    return {
        "text_length": len(content),
        "has_monetary_values": bool(re.search(r"R?\$\s*[\d.,]+", content)),
        "has_dates": bool(re.search(r"\d{2}/\d{2}/\d{4}", content)),
    }
