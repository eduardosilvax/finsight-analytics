"""
FinSight Analytics - MinIO Storage Adapter

S3-compatible object storage implementation using MinIO.
Handles document uploads, downloads, and URL generation.
"""
import io
from datetime import timedelta
from typing import BinaryIO
from uuid import uuid4

import structlog
from minio import Minio
from minio.error import S3Error

from src.api.config import settings
from src.api.core.ports import StoragePort

logger = structlog.get_logger()


class MinioStorageAdapter(StoragePort):
    """
    MinIO/S3 storage adapter.

    Provides object storage capabilities for document handling.
    Supports both MinIO (local) and AWS S3 (production).
    """

    def __init__(
        self,
        endpoint: str | None = None,
        access_key: str | None = None,
        secret_key: str | None = None,
        bucket: str = "finsight-documents",
        secure: bool = False,
    ) -> None:
        """
        Initialize MinIO client.

        Args:
            endpoint: MinIO/S3 endpoint (host:port)
            access_key: Access key ID
            secret_key: Secret access key
            bucket: Default bucket name
            secure: Use HTTPS (True for production)
        """
        self._endpoint = endpoint or f"{settings.minio_host}:{settings.minio_port}"
        self._bucket = bucket
        self._secure = secure

        self._client = Minio(
            self._endpoint,
            access_key=access_key or settings.minio_access_key,
            secret_key=secret_key or settings.minio_secret_key,
            secure=secure,
        )

        # Ensure bucket exists
        self._ensure_bucket()

    def _ensure_bucket(self) -> None:
        """Create bucket if it doesn't exist."""
        try:
            if not self._client.bucket_exists(self._bucket):
                self._client.make_bucket(self._bucket)
                logger.info("Created bucket", bucket=self._bucket)
        except S3Error as e:
            logger.error("Failed to create bucket", error=str(e))
            raise

    async def upload(
        self,
        file: BinaryIO,
        filename: str,
        content_type: str,
        folder: str = "",
    ) -> str:
        """
        Upload a file to storage.

        Args:
            file: File-like object to upload
            filename: Original filename
            content_type: MIME type
            folder: Optional folder path

        Returns:
            Storage path (object key)
        """
        # Generate unique path
        unique_id = str(uuid4())[:8]
        safe_filename = filename.replace(" ", "_")
        object_name = f"{folder}/{unique_id}_{safe_filename}".lstrip("/")

        # Get file size
        file.seek(0, 2)  # Seek to end
        file_size = file.tell()
        file.seek(0)  # Reset to beginning

        logger.info(
            "Uploading file",
            filename=filename,
            object_name=object_name,
            size=file_size,
        )

        try:
            self._client.put_object(
                bucket_name=self._bucket,
                object_name=object_name,
                data=file,
                length=file_size,
                content_type=content_type,
            )
            logger.info("File uploaded", object_name=object_name)
            return object_name

        except S3Error as e:
            logger.error("Upload failed", error=str(e))
            raise

    async def download(self, path: str) -> bytes:
        """
        Download a file from storage.

        Args:
            path: Object key/path

        Returns:
            File contents as bytes
        """
        logger.debug("Downloading file", path=path)

        try:
            response = self._client.get_object(self._bucket, path)
            data = response.read()
            response.close()
            response.release_conn()
            return data

        except S3Error as e:
            logger.error("Download failed", path=path, error=str(e))
            raise

    async def delete(self, path: str) -> bool:
        """
        Delete a file from storage.

        Args:
            path: Object key/path

        Returns:
            True if deleted successfully
        """
        logger.warning("Deleting file", path=path)

        try:
            self._client.remove_object(self._bucket, path)
            return True
        except S3Error as e:
            logger.error("Delete failed", path=path, error=str(e))
            return False

    async def get_url(
        self,
        path: str,
        expires_in: timedelta = timedelta(hours=1),
    ) -> str:
        """
        Generate a presigned URL for file access.

        Args:
            path: Object key/path
            expires_in: URL expiration time

        Returns:
            Presigned URL string
        """
        try:
            url = self._client.presigned_get_object(
                bucket_name=self._bucket,
                object_name=path,
                expires=expires_in,
            )
            return url
        except S3Error as e:
            logger.error("URL generation failed", path=path, error=str(e))
            raise

    async def exists(self, path: str) -> bool:
        """
        Check if a file exists.

        Args:
            path: Object key/path

        Returns:
            True if file exists
        """
        try:
            self._client.stat_object(self._bucket, path)
            return True
        except S3Error:
            return False

    async def list_files(
        self,
        prefix: str = "",
        limit: int = 100,
    ) -> list[dict]:
        """
        List files in storage.

        Args:
            prefix: Filter by path prefix
            limit: Maximum number of results

        Returns:
            List of file metadata dicts
        """
        files = []
        objects = self._client.list_objects(
            self._bucket,
            prefix=prefix,
            recursive=True,
        )

        for i, obj in enumerate(objects):
            if i >= limit:
                break
            files.append({
                "name": obj.object_name,
                "size": obj.size,
                "modified": obj.last_modified,
                "etag": obj.etag,
            })

        return files
