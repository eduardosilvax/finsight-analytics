"""
FinSight Analytics API - Configuration Module

This module uses pydantic-settings for type-safe configuration management.
"""
from functools import lru_cache
from typing import Literal

from pydantic import Field, PostgresDsn, RedisDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ===== Environment =====
    environment: Literal["development", "staging", "production"] = "development"
    debug: bool = True
    log_level: str = "INFO"

    # ===== API =====
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_workers: int = 1
    api_prefix: str = "/api/v1"

    # ===== Security & JWT =====
    secret_key: str = Field(default="change-me-in-production-use-openssl-rand-hex-32")
    jwt_secret: str = Field(default="jwt-secret-change-in-production")
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60
    access_token_expire_minutes: int = 30

    # ===== CORS =====
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:8501"]

    # ===== Database =====
    database_url: str = Field(
        default="postgresql+asyncpg://finsight:finsight@localhost:5432/finsight_db"
    )
    database_sync_url: str = Field(
        default="postgresql://finsight:finsight@localhost:5432/finsight_db"
    )
    database_pool_size: int = 5
    database_max_overflow: int = 10

    # ===== Redis =====
    redis_url: RedisDsn = Field(default="redis://localhost:6379/0")
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"

    # ===== Kafka =====
    kafka_bootstrap_servers: str = "localhost:9092"
    kafka_consumer_group: str = "finsight-consumers"

    # ===== MinIO =====
    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = "minio_access_key"
    minio_secret_key: str = "minio_secret_key"
    minio_bucket: str = "finsight-documents"
    minio_secure: bool = False

    # ===== ChromaDB =====
    chroma_host: str = "localhost"
    chroma_port: int = 8001
    chroma_collection: str = "finsight_embeddings"

    # ===== OpenAI =====
    openai_api_key: str = Field(default="")
    openai_model: str = "gpt-4-turbo-preview"
    openai_embedding_model: str = "text-embedding-3-small"

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @property
    def chroma_url(self) -> str:
        return f"http://{self.chroma_host}:{self.chroma_port}"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
