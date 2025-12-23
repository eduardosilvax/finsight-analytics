# 🏦 FinSight Analytics Platform

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-00a393?logo=fastapi&logoColor=white)
![dbt](https://img.shields.io/badge/dbt-1.7+-FF694B?logo=dbt&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green.svg)

**Intelligent Credit Analysis & Financial Document Processing Platform**

[Architecture](#-architecture) • [Quick Start](#-quick-start) • [Tech Stack](#-tech-stack) • [Documentation](#-documentation)

</div>

---

## 📋 Overview

FinSight Analytics is a **modern data platform** built for fintechs, demonstrating enterprise-grade **Analytics Engineering** and **Data Engineering** capabilities. The platform processes financial documents with AI, generates credit scores, and provides real-time analytics through an intuitive dashboard.

### Key Features

- 🔄 **End-to-End Data Pipeline** - From raw documents to actionable insights
- 🤖 **AI-Powered Document Analysis** - Using LangGraph agents and LLMs
- 📊 **dbt Transformation Layer** - Medallion architecture (Bronze→Silver→Gold)
- 📈 **Real-time Dashboard** - Interactive Streamlit visualizations
- 🔐 **Production-Ready** - Auth, monitoring, CI/CD included
- ☁️ **Cloud-Native** - Terraform IaC for AWS deployment

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              DATA SOURCES                                    │
├─────────────────┬─────────────────┬─────────────────────────────────────────┤
│   📄 Documents  │   📊 CSV/APIs   │              🔄 Events                  │
│  (PDF, DOCX)    │   (REST/Batch)  │            (Streaming)                  │
└────────┬────────┴────────┬────────┴──────────────────┬──────────────────────┘
         │                 │                           │
         ▼                 ▼                           ▼
┌─────────────────┐ ┌─────────────────┐     ┌─────────────────────────────────┐
│ Unstructured.IO │ │  FastAPI REST   │     │        Apache Kafka             │
│   OCR/Parser    │ │   Ingestion     │     │     Event Streaming             │
└────────┬────────┘ └────────┬────────┘     └──────────────┬──────────────────┘
         │                   │                             │
         ▼                   ▼                             ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          PROCESSING LAYER                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────────────────┐  │
│  │   LangGraph     │  │   PostgreSQL    │  │        ChromaDB             │  │
│  │   AI Agents     │  │   + TimescaleDB │  │      Vector Store           │  │
│  └────────┬────────┘  └────────┬────────┘  └──────────────┬──────────────┘  │
└───────────┼────────────────────┼─────────────────────────┼──────────────────┘
            │                    │                         │
            ▼                    ▼                         ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                        TRANSFORMATION LAYER (dbt)                            │
├─────────────────────────────────────────────────────────────────────────────┤
│   🥉 Bronze (Staging)  →   🥈 Silver (Intermediate)  →   🥇 Gold (Marts)    │
└─────────────────────────────────────────────────────────────────────────────┘
            │                                              │
            ▼                                              ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           SERVING LAYER                                      │
├─────────────────────────────────────────────────────────────────────────────┤
│     ┌────────────────────────────┐    ┌────────────────────────────────┐    │
│     │    FastAPI REST API        │    │     Streamlit Dashboard        │    │
│     │    /api/v1/*               │    │     Real-time Analytics        │    │
│     └────────────────────────────┘    └────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 🛠️ Tech Stack

| Layer              | Technology              | Purpose                    |
| ------------------ | ----------------------- | -------------------------- |
| **API**            | FastAPI, Pydantic       | High-performance REST API  |
| **Frontend**       | Streamlit, Plotly       | Interactive dashboards     |
| **Database**       | PostgreSQL, TimescaleDB | Relational + time-series   |
| **Vector Store**   | ChromaDB                | Semantic search, RAG       |
| **Transformation** | dbt-core                | SQL-based ELT              |
| **Orchestration**  | Apache Airflow          | Workflow scheduling        |
| **Streaming**      | Apache Kafka            | Event-driven processing    |
| **AI/ML**          | LangGraph, LangChain    | Agentic AI workflows       |
| **Document AI**    | Unstructured.IO         | OCR, document parsing      |
| **IaC**            | Terraform               | AWS infrastructure         |
| **Queue**          | Redis, Celery           | Async task processing      |
| **Storage**        | MinIO                   | S3-compatible object store |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Docker & Docker Compose
- Poetry (optional, recommended)

### 1. Clone & Setup

```bash
git clone https://github.com/yourusername/finsight-analytics.git
cd finsight-analytics

# Copy environment template
cp .env.example .env
# Edit .env with your API keys (OpenAI, etc.)
```

### 2. Start Infrastructure

```bash
# Start all services (PostgreSQL, Kafka, Redis, MinIO, Airflow)
docker-compose up -d

# Wait for services to be healthy
docker-compose ps
```

### 3. Install Dependencies

```bash
# Using Poetry (recommended)
poetry install --with dbt,streamlit,dev

# Or using pip
pip install -e ".[dbt,streamlit,dev]"
```

### 4. Initialize Database

```bash
# Run migrations
poetry run alembic upgrade head

# Run dbt models
cd dbt && poetry run dbt run --profiles-dir .
```

### 5. Launch Applications

```bash
# Terminal 1: Start API
poetry run uvicorn src.api.main:app --reload --port 8000

# Terminal 2: Start Dashboard
poetry run streamlit run src/streamlit/app.py --server.port 8501
```

### 6. Access

| Service      | URL                        |
| ------------ | -------------------------- |
| 📊 Dashboard | http://localhost:8501      |
| 🔌 API Docs  | http://localhost:8000/docs |
| 🌀 Airflow   | http://localhost:8080      |
| 📦 MinIO     | http://localhost:9001      |

---

## 📁 Project Structure

```
finsight-analytics/
├── src/
│   ├── api/                    # FastAPI application (Hexagonal Architecture)
│   │   ├── core/               # Business logic (domain, services, ports)
│   │   ├── adapters/           # External integrations (repositories, clients)
│   │   └── entrypoints/        # API routes and event handlers
│   ├── agents/                 # LangGraph AI agents
│   │   ├── document_analyzer/  # Document processing agent
│   │   ├── credit_scorer/      # Credit analysis agent
│   │   └── qa_agent/           # Q&A chatbot agent
│   ├── processors/             # Data processors (OCR, embeddings)
│   └── streamlit/              # Frontend dashboard
├── dbt/                        # dbt transformation project
│   ├── models/
│   │   ├── staging/            # 🥉 Bronze layer
│   │   ├── intermediate/       # 🥈 Silver layer
│   │   └── marts/              # 🥇 Gold layer
│   └── tests/                  # Data quality tests
├── airflow/                    # Orchestration DAGs
├── infrastructure/             # Docker & Terraform
├── tests/                      # Unit, integration, e2e tests
└── docs/                       # Documentation
```

---

## 📖 Documentation

| Document                                   | Description               |
| ------------------------------------------ | ------------------------- |
| [Architecture](docs/architecture.md)       | System design & decisions |
| [API Reference](docs/api.md)               | REST API documentation    |
| [Data Dictionary](docs/data_dictionary.md) | Data models & schemas     |
| [dbt Docs](dbt/README.md)                  | Transformation layer      |
| [Contributing](CONTRIBUTING.md)            | How to contribute         |

---

## 🧪 Testing

```bash
# Run all tests
poetry run pytest

# With coverage
poetry run pytest --cov=src --cov-report=html

# Run specific test types
poetry run pytest tests/unit
poetry run pytest tests/integration
poetry run pytest tests/e2e

# Run dbt tests
cd dbt && poetry run dbt test
```

---

## 🔧 Development

```bash
# Install pre-commit hooks
poetry run pre-commit install

# Run linting
poetry run ruff check src
poetry run black src --check

# Run type checking
poetry run mypy src

# Format code
poetry run black src
poetry run ruff check src --fix
```

---

## 📊 Makefile Commands

```bash
make dev          # Start local development environment
make test         # Run all tests
make lint         # Run linting and type checking
make format       # Format code
make build        # Build Docker images
make deploy-dev   # Deploy to dev environment
make docs         # Generate documentation
```

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

<div align="center">

**Built with ❤️ for the Analytics Engineering community**

</div>
