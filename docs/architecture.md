# Architecture Overview

## System Architecture

This document describes the technical architecture of FinSight Analytics.

## High-Level Overview

FinSight Analytics is built using a **hexagonal architecture** (ports and adapters) pattern,
ensuring clean separation between business logic and external dependencies.

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           PRESENTATION LAYER                             │
├─────────────────────────────────────────────────────────────────────────┤
│  Streamlit Dashboard          │          FastAPI REST API               │
│  (src/streamlit/)             │          (src/api/entrypoints/)         │
└───────────────────────────────┴─────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                           APPLICATION LAYER                              │
├─────────────────────────────────────────────────────────────────────────┤
│  Services                     │          Ports (Interfaces)             │
│  - CreditScoringService       │          - CustomerRepositoryPort       │
│  - DocumentProcessingService  │          - DocumentStoragePort          │
│  (src/api/core/services/)     │          - VectorStorePort              │
└───────────────────────────────┴─────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                            DOMAIN LAYER                                  │
├─────────────────────────────────────────────────────────────────────────┤
│  Entities                     │          Value Objects                   │
│  - Customer                   │          - CreditRiskLevel              │
│  - Transaction                │          - DocumentType                  │
│  - Document                   │          - TransactionType               │
│  - CreditScore                │                                          │
│  (src/api/core/domain/)       │                                          │
└───────────────────────────────┴─────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                          INFRASTRUCTURE LAYER                            │
├─────────────────────────────────────────────────────────────────────────┤
│  Adapters                                                                │
│  - PostgresCustomerRepository    - MinioDocumentStorage                 │
│  - ChromaDBVectorStore           - KafkaEventPublisher                  │
│  - OpenAIEmbeddingService        - OpenAILLMService                     │
│  (src/api/adapters/)                                                     │
└─────────────────────────────────────────────────────────────────────────┘
```

## Data Flow

1. **Document Ingestion**

   - User uploads document via Streamlit or API
   - File stored in MinIO (S3-compatible)
   - Kafka event triggers async processing

2. **Document Processing**

   - LangGraph agent orchestrates parsing
   - Unstructured.IO extracts text
   - OpenAI generates embeddings
   - ChromaDB stores vectors

3. **Credit Scoring**

   - Service aggregates customer data
   - Multi-factor scoring algorithm runs
   - AI generates summary and recommendations
   - Score persisted to PostgreSQL

4. **Analytics**
   - Airflow schedules dbt transformations
   - Medallion architecture: Bronze → Silver → Gold
   - Streamlit queries marts for visualization

## Technology Decisions

| Decision      | Choice                   | Rationale                                        |
| ------------- | ------------------------ | ------------------------------------------------ |
| API Framework | FastAPI                  | Async-native, OpenAPI docs, Pydantic integration |
| Database      | PostgreSQL + TimescaleDB | Reliable, time-series extension for metrics      |
| Vector Store  | ChromaDB                 | Open-source, easy setup, good performance        |
| Orchestration | Airflow                  | Industry standard, robust scheduling             |
| AI Framework  | LangGraph                | State machine for complex agents                 |
| Frontend      | Streamlit                | Rapid prototyping for data apps                  |
| IaC           | Terraform                | Multi-cloud, declarative, state management       |

## Security Considerations

- JWT-based authentication for API
- Environment-based secrets management
- HTTPS enforced in production
- Role-based access control (RBAC)
- Data encryption at rest and in transit
