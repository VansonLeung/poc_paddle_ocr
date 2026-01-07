"""
File service for handling document upload, storage, and retrieval operations.
"""

import shutil
import uuid
from pathlib import Path
from typing import BinaryIO

from src.core.config import settings
from src.core.exceptions import FileProcessingError


class FileService:
    """Service for file operations."""

    @staticmethod
    def generate_unique_filename(original_filename: str) -> str:
        """
        Generate a unique filename for storage.

        Args:
            original_filename: Original filename from upload

        Returns:
            str: Unique filename with UUID prefix
        """
        file_extension = Path(original_filename).suffix
        unique_id = str(uuid.uuid4())
        return f"{unique_id}{file_extension}"

    @staticmethod
    def save_upload_file(
        file: BinaryIO,
        filename: str,
        mime_type: str
    ) -> tuple[str, str]:
        """
        Save an uploaded file to disk.

        Args:
            file: File-like object to save
            filename: Original filename
            mime_type: MIME type of the file

        Returns:
            tuple[str, str]: (relative_path, full_path) to saved file

        Raises:
            FileProcessingError: If file save operation fails
        """
        try:
            # Generate unique filename
            unique_filename = FileService.generate_unique_filename(filename)

            # Create relative path (for database storage)
            relative_path = f"uploads/{unique_filename}"

            # Create full path
            full_path = settings.upload_path / unique_filename

            # Ensure upload directory exists
            settings.upload_path.mkdir(parents=True, exist_ok=True)

            # Save file
            with open(full_path, "wb") as buffer:
                shutil.copyfileobj(file, buffer)

            return relative_path, str(full_path)

        except OSError as e:
            raise FileProcessingError(
                f"Failed to save file '{filename}': {str(e)}",
                details={"filename": filename, "error": str(e)}
            ) from e

    @staticmethod
    def get_file_path(relative_path: str) -> Path:
        """
        Get the full file path from a relative path.

        Args:
            relative_path: Relative path stored in database

        Returns:
            Path: Full path to the file
        """
        if relative_path.startswith("uploads/"):
            filename = relative_path.replace("uploads/", "")
            return settings.upload_path / filename
        else:
            # Handle other path patterns if needed
            return Path(relative_path)

    @staticmethod
    def delete_file(relative_path: str) -> bool:
        """
        Delete a file from storage.

        Args:
            relative_path: Relative path to the file

        Returns:
            bool: True if file was deleted, False if it didn't exist
        """
        try:
            file_path = FileService.get_file_path(relative_path)
            if file_path.exists():
                file_path.unlink()
                return True
            return False
        except OSError:
            return False

    @staticmethod
    def get_file_size(relative_path: str) -> int:
        """
        Get the size of a stored file.

        Args:
            relative_path: Relative path to the file

        Returns:
            int: File size in bytes

        Raises:
            FileProcessingError: If file cannot be accessed
        """
        try:
            file_path = FileService.get_file_path(relative_path)
            return file_path.stat().st_size
        except OSError as e:
            raise FileProcessingError(
                f"Cannot get file size for '{relative_path}': {str(e)}",
                details={"path": relative_path, "error": str(e)}
            ) from e

    @staticmethod
    def file_exists(relative_path: str) -> bool:
        """
        Check if a file exists in storage.

        Args:
            relative_path: Relative path to the file

        Returns:
            bool: True if file exists
        """
        file_path = FileService.get_file_path(relative_path)
        return file_path.exists() and file_path.is_file()
