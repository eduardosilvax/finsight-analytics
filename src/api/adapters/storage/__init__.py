"""
FinSight Analytics - Storage Adapters

Object storage implementations (MinIO, S3).
"""
from src.api.adapters.storage.minio_adapter import MinioStorageAdapter

__all__ = ["MinioStorageAdapter"]
