"""
FinSight Analytics - Document Processing Service

Handles document upload, parsing with Unstructured.IO,
and embedding generation for vector search.
"""
import structlog
from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from src.api.core.domain import Document, DocumentChunk, DocumentType
from src.api.core.ports import (
    DocumentRepositoryPort,
    DocumentStoragePort,
    EmbeddingServicePort,
    EventPublisherPort,
    VectorStorePort,
)

logger = structlog.get_logger()


class DocumentProcessingService:
    """
    Service for processing financial documents.

    Pipeline:
    1. Upload to object storage (MinIO/S3)
    2. Parse with Unstructured.IO
    3. Generate embeddings
    4. Store in vector database
    5. Extract structured data
    """

    def __init__(
        self,
        document_repo: DocumentRepositoryPort,
        document_storage: DocumentStoragePort,
        vector_store: VectorStorePort,
        embedding_service: EmbeddingServicePort,
        event_publisher: EventPublisherPort | None = None,
    ):
        self.document_repo = document_repo
        self.document_storage = document_storage
        self.vector_store = vector_store
        self.embedding_service = embedding_service
        self.event_publisher = event_publisher

    async def upload_document(
        self,
        customer_id: UUID,
        file_content: bytes,
        filename: str,
        content_type: str,
        document_type: DocumentType,
    ) -> Document:
        """
        Upload a document for processing.

        Returns:
            Document record with pending status
        """
        log = logger.bind(
            customer_id=str(customer_id),
            filename=filename,
            document_type=document_type.value,
        )
        log.info("Uploading document")

        # Upload to object storage
        storage_path = await self.document_storage.upload(
            file_content, filename, content_type
        )

        # Create document record
        document = Document(
            customer_id=customer_id,
            type=document_type,
            filename=filename,
            file_path=storage_path,
            file_size=len(file_content),
            mime_type=content_type,
            status="pending",
        )

        # Persist document record
        saved_document = await self.document_repo.create(document)

        # Publish event for async processing
        if self.event_publisher:
            await self.event_publisher.publish(
                "documents.uploaded",
                {
                    "document_id": str(saved_document.id),
                    "customer_id": str(customer_id),
                    "filename": filename,
                    "document_type": document_type.value,
                },
            )

        log.info("Document uploaded", document_id=str(saved_document.id))
        return saved_document

    async def process_document(self, document_id: UUID) -> Document:
        """
        Process a document: parse, extract, embed.

        This is typically called asynchronously via Celery or Kafka consumer.
        """
        log = logger.bind(document_id=str(document_id))
        log.info("Processing document")

        # Get document record
        document = await self.document_repo.get_by_id(document_id)
        if not document:
            raise ValueError(f"Document {document_id} not found")

        try:
            # Update status
            document.status = "processing"
            await self.document_repo.update(document)

            # Download file content
            file_content = await self.document_storage.download(document.file_path)

            # Parse document (Unstructured.IO integration point)
            parsed_content = await self._parse_document(file_content, document.mime_type)

            # Chunk content for embedding
            chunks = self._chunk_content(document.id, parsed_content)

            # Generate embeddings
            if chunks:
                embeddings = await self.embedding_service.embed_batch(
                    [chunk.content for chunk in chunks]
                )

                # Store in vector database
                chunk_dicts = [
                    {
                        "id": chunk.id,
                        "document_id": str(chunk.document_id),
                        "content": chunk.content,
                        "chunk_index": chunk.chunk_index,
                        "metadata": chunk.metadata,
                    }
                    for chunk in chunks
                ]
                embedding_ids = await self.vector_store.add_documents(chunk_dicts, embeddings)

                document.embedding_id = embedding_ids[0] if embedding_ids else None

            # Extract structured data
            extracted_data = self._extract_structured_data(parsed_content, document.type)
            document.extracted_data = extracted_data

            # Update status
            document.status = "processed"
            document.updated_at = datetime.utcnow()
            saved_document = await self.document_repo.update(document)

            log.info("Document processed successfully")
            return saved_document

        except Exception as e:
            log.error("Document processing failed", error=str(e))
            document.status = "failed"
            document.metadata["error"] = str(e)
            await self.document_repo.update(document)
            raise

    async def _parse_document(self, content: bytes, mime_type: str) -> str:
        """
        Parse document content using Unstructured.IO.

        This is a placeholder for actual Unstructured integration.
        """
        # TODO: Integrate with Unstructured.IO
        # from unstructured.partition.auto import partition

        # For now, return decoded text for text files
        if "text" in mime_type:
            return content.decode("utf-8", errors="ignore")

        # For PDFs and other formats, return placeholder
        # In production, use: elements = partition(file=io.BytesIO(content))
        return f"[Parsed content from {mime_type}]"

    def _chunk_content(
        self, document_id: UUID, content: str, chunk_size: int = 500, overlap: int = 50
    ) -> list[DocumentChunk]:
        """
        Split content into overlapping chunks for embedding.
        """
        if not content:
            return []

        chunks = []
        start = 0
        chunk_index = 0

        while start < len(content):
            end = start + chunk_size
            chunk_text = content[start:end]

            if chunk_text.strip():
                chunks.append(
                    DocumentChunk(
                        id=str(uuid4()),
                        document_id=document_id,
                        content=chunk_text,
                        chunk_index=chunk_index,
                        metadata={"start": start, "end": end},
                    )
                )
                chunk_index += 1

            start = end - overlap

        return chunks

    def _extract_structured_data(
        self, content: str, document_type: DocumentType
    ) -> dict[str, Any]:
        """
        Extract structured data based on document type.

        Uses regex patterns and NLP for extraction.
        """
        extracted: dict[str, Any] = {
            "raw_text_length": len(content),
            "processed_at": datetime.utcnow().isoformat(),
        }

        # Type-specific extraction (placeholder for NER/regex)
        if document_type == DocumentType.BANK_STATEMENT:
            extracted["document_category"] = "financial"
            # Extract: account number, period, balance, transactions

        elif document_type == DocumentType.INCOME_PROOF:
            extracted["document_category"] = "income"
            # Extract: employer, salary, period

        elif document_type == DocumentType.TAX_RETURN:
            extracted["document_category"] = "tax"
            # Extract: year, total income, deductions

        return extracted

    async def search_documents(
        self, query: str, customer_id: UUID | None = None, top_k: int = 5
    ) -> list[dict[str, Any]]:
        """
        Search documents using semantic similarity.
        """
        # Generate query embedding
        query_embedding = await self.embedding_service.embed_text(query)

        # Search vector store
        results = await self.vector_store.search(query_embedding, top_k=top_k)

        # Filter by customer if specified
        if customer_id:
            results = [
                r for r in results
                if r.get("metadata", {}).get("customer_id") == str(customer_id)
            ]

        return results

    async def get_document(self, document_id: UUID) -> Document | None:
        """Get document by ID."""
        return await self.document_repo.get_by_id(document_id)

    async def get_download_url(self, document_id: UUID) -> str:
        """Get presigned URL for document download."""
        document = await self.document_repo.get_by_id(document_id)
        if not document:
            raise ValueError(f"Document {document_id} not found")

        return await self.document_storage.get_url(document.file_path)
