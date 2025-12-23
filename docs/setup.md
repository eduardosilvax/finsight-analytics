# 🛠️ Setup Guide

Complete installation and configuration guide for FinSight Analytics.

---

## Prerequisites

| Requirement    | Version | Check Command              |
| -------------- | ------- | -------------------------- |
| Docker         | 20.10+  | `docker --version`         |
| Docker Compose | 2.0+    | `docker-compose --version` |
| Git            | 2.30+   | `git --version`            |

> **Note:** Python is optional for local development - the app runs fully in Docker.

---

## Quick Setup (Docker)

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/finsight-analytics.git
cd finsight-analytics
```

### 2. Configure Environment

```bash
# Copy template
cp .env.example .env

# Edit with your API keys
nano .env  # or code .env
```

**Required variables:**

```env
OPENAI_API_KEY=sk-your-openai-key-here
```

### 3. Start Services

```bash
# Start all infrastructure
docker-compose -f infrastructure/docker/docker-compose.yml up -d

# Check services are healthy
docker-compose -f infrastructure/docker/docker-compose.yml ps
```

### 4. Access Applications

| Service           | URL                        | Credentials       |
| ----------------- | -------------------------- | ----------------- |
| **Dashboard**     | http://localhost:8501      | -                 |
| **API Docs**      | http://localhost:8000/docs | -                 |
| **MinIO Console** | http://localhost:9001      | minio / minio123  |
| **Airflow**       | http://localhost:8080      | airflow / airflow |

---

## Local Development Setup

For development without Docker:

### 1. Install Python 3.11

```bash
# macOS
brew install python@3.11

# Ubuntu
sudo apt install python3.11

# Windows
# Download from python.org
```

### 2. Install Poetry

```bash
curl -sSL https://install.python-poetry.org | python3 -
```

### 3. Install Dependencies

```bash
cd finsight-analytics
poetry install --with streamlit,dev
```

### 4. Start Infrastructure Only

```bash
docker-compose -f infrastructure/docker/docker-compose.yml up -d postgres redis chromadb minio
```

### 5. Run Applications

```bash
# Terminal 1: API
poetry run uvicorn src.api.main:app --reload --port 8000

# Terminal 2: Dashboard
poetry run streamlit run src/streamlit/app.py
```

---

## Troubleshooting

### Docker Issues

**Port already in use:**

```bash
# Find process using port
lsof -i :8501
# Kill it
kill -9 <PID>
```

**Container not starting:**

```bash
# Check logs
docker logs finsight-postgres
docker logs finsight-dashboard

# Restart
docker-compose -f infrastructure/docker/docker-compose.yml restart
```

**Out of disk space:**

```bash
# Clean Docker
docker system prune -a
```

### Database Issues

**Connection refused:**

1. Wait 30 seconds for PostgreSQL to initialize
2. Check if container is running: `docker ps`
3. Check logs: `docker logs finsight-postgres`

**Permission denied:**

```bash
# Reset volumes
docker-compose -f infrastructure/docker/docker-compose.yml down -v
docker-compose -f infrastructure/docker/docker-compose.yml up -d
```

### Python/Poetry Issues

**SSL Certificate Error (Python 3.15):**

```bash
# Install certificates
pip3 install certifi
# Or use Python 3.11/3.12 instead
```

**Poetry not found:**

```bash
export PATH="$HOME/.local/bin:$PATH"
```

---

## Environment Variables

| Variable         | Description           | Default                                                     |
| ---------------- | --------------------- | ----------------------------------------------------------- |
| `OPENAI_API_KEY` | OpenAI API key        | Required                                                    |
| `DATABASE_URL`   | PostgreSQL connection | `postgresql://finsight:finsight@localhost:5432/finsight_db` |
| `REDIS_URL`      | Redis connection      | `redis://localhost:6379/0`                                  |
| `MINIO_ENDPOINT` | MinIO endpoint        | `localhost:9000`                                            |
| `CHROMA_HOST`    | ChromaDB host         | `localhost`                                                 |
| `CHROMA_PORT`    | ChromaDB port         | `8001`                                                      |
| `API_DEBUG`      | Debug mode            | `true`                                                      |

---

## Verifying Installation

```bash
# Check all services
docker-compose -f infrastructure/docker/docker-compose.yml ps

# Expected output:
# NAME                STATUS
# finsight-dashboard  Up (healthy)
# finsight-postgres   Up (healthy)
# finsight-redis      Up (healthy)

# Test API health
curl http://localhost:8000/health

# Test Dashboard
open http://localhost:8501
```

---

## Stopping Services

```bash
# Stop all
docker-compose -f infrastructure/docker/docker-compose.yml down

# Stop and remove data
docker-compose -f infrastructure/docker/docker-compose.yml down -v
```
