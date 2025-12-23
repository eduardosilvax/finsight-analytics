"""
FinSight Analytics - Document Analyzer Graph

Main LangGraph definition for intelligent document analysis.
Implements a state machine for multi-step document processing.
"""
from typing import Any

from langgraph.graph import END, StateGraph

from src.agents.document_analyzer.nodes import (
    generate_embeddings,
    generate_summary,
    parse_document,
    should_continue,
    validate_entities,
)
from src.agents.document_analyzer.state import (
    DocumentAnalyzerState,
    create_initial_state,
)


def create_document_analyzer_graph() -> StateGraph:
    """
    Create the document analyzer state graph.

    Pipeline:
    1. Parse Document → Extract raw entities
    2. Validate Entities → Check completeness
    3. Generate Embeddings → Store for semantic search
    4. Generate Summary → Create AI summary

    Returns:
        Compiled StateGraph ready for execution
    """
    # Initialize graph with state schema
    graph = StateGraph(DocumentAnalyzerState)

    # Add nodes
    graph.add_node("parse_document", parse_document)
    graph.add_node("validate_entities", validate_entities)
    graph.add_node("generate_embeddings", generate_embeddings)
    graph.add_node("generate_summary", generate_summary)

    # Define edges (flow)
    graph.set_entry_point("parse_document")

    graph.add_edge("parse_document", "validate_entities")

    # Conditional edge based on validation
    graph.add_conditional_edges(
        "validate_entities",
        should_continue,
        {
            "continue": "generate_embeddings",
            "continue_with_warnings": "generate_embeddings",
            "end_with_error": "generate_summary",  # Skip embeddings but generate summary
        },
    )

    graph.add_edge("generate_embeddings", "generate_summary")
    graph.add_edge("generate_summary", END)

    return graph


# Compile the graph for reuse
_graph = create_document_analyzer_graph()
document_analyzer = _graph.compile()


async def analyze_document(
    content: str, document_type: str, customer_id: str
) -> dict[str, Any]:
    """
    Analyze a document using the LangGraph agent.

    Args:
        content: Raw document text content
        document_type: Type of financial document
        customer_id: Customer UUID

    Returns:
        Analysis result with summary, extracted data, and confidence
    """
    initial_state = create_initial_state(content, document_type, customer_id)

    # Run the graph
    final_state = await document_analyzer.ainvoke(initial_state)

    return {
        "summary": final_state["summary"],
        "extracted_data": final_state["extracted_data"],
        "confidence_score": final_state["confidence_score"],
        "validation": final_state["validation_result"],
        "embeddings_stored": final_state["embeddings_stored"],
        "errors": final_state["errors"],
    }


# Export
__all__ = ["document_analyzer", "analyze_document", "create_document_analyzer_graph"]
