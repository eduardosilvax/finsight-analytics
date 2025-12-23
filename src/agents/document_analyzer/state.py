"""
FinSight Analytics - Document Analyzer Agent

LangGraph-based agent for intelligent document analysis.
Uses state machine architecture for multi-step document processing.
"""
from typing import Annotated, Any, TypedDict

from langgraph.graph import END, StateGraph
from langgraph.graph.message import add_messages


class DocumentAnalyzerState(TypedDict):
    """State for the document analyzer agent."""

    # Input
    document_content: str
    document_type: str
    customer_id: str

    # Processing state
    messages: Annotated[list, add_messages]
    parsed_entities: dict[str, Any]
    validation_result: dict[str, Any]
    embeddings_stored: bool

    # Output
    summary: str
    extracted_data: dict[str, Any]
    confidence_score: float
    errors: list[str]


def create_initial_state(
    content: str, doc_type: str, customer_id: str
) -> DocumentAnalyzerState:
    """Create initial state for document analysis."""
    return DocumentAnalyzerState(
        document_content=content,
        document_type=doc_type,
        customer_id=customer_id,
        messages=[],
        parsed_entities={},
        validation_result={},
        embeddings_stored=False,
        summary="",
        extracted_data={},
        confidence_score=0.0,
        errors=[],
    )
