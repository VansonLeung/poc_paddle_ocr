"""
File validation utilities for document upload processing.
Provides validation for file types, sizes, and content integrity.
"""

import os
from pathlib import Path
from typing import BinaryIO

from src.core.config import settings
from src.core.exceptions import FileProcessingError, ValidationError

ALLOWED_MIME_TYPES = {
    "application/pdf",
    "image/png",
    "image/jpeg",
    "image/jpg",
}

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".png",
    ".jpg",
    ".jpeg",
}


def validate_file_size(file_size: int) -> None:
    """
    Validate file size against configured limits.

    Args:
        file_size: Size of the file in bytes

    Raises:
        ValidationError: If file size exceeds the maximum allowed size
    """
    if file_size > settings.max_file_size:
        raise ValidationError(
            f"File size {file_size} bytes exceeds maximum allowed size of {settings.max_file_size} bytes",
            details={
                "file_size": file_size,
                "max_file_size": settings.max_file_size
            }
        )

    if file_size == 0:
        raise ValidationError(
            "File is empty",
            details={"file_size": file_size}
        )


def validate_mime_type(mime_type: str) -> None:
    """
    Validate MIME type against allowed types.

    Args:
        mime_type: MIME type of the file

    Raises:
        ValidationError: If MIME type is not allowed
    """
    if mime_type not in ALLOWED_MIME_TYPES:
        raise ValidationError(
            f"MIME type '{mime_type}' is not allowed. Allowed types: {', '.join(ALLOWED_MIME_TYPES)}",
            details={
                "mime_type": mime_type,
                "allowed_types": list(ALLOWED_MIME_TYPES)
            }
        )


def validate_file_extension(filename: str) -> None:
    """
    Validate file extension against allowed extensions.

    Args:
        filename: Name of the file

    Raises:
        ValidationError: If file extension is not allowed
    """
    file_path = Path(filename)
    extension = file_path.suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValidationError(
            f"File extension '{extension}' is not allowed. Allowed extensions: {', '.join(ALLOWED_EXTENSIONS)}",
            details={
                "extension": extension,
                "allowed_extensions": list(ALLOWED_EXTENSIONS)
            }
        )


def validate_file_content(file: BinaryIO, mime_type: str) -> None:
    """
    Validate file content for basic integrity checks.

    Args:
        file: File-like object to validate
        mime_type: MIME type of the file

    Raises:
        FileProcessingError: If file content validation fails
    """
    try:
        # Read first few bytes to check file signature
        file.seek(0)
        header = file.read(64)
        file.seek(0)  # Reset file pointer

        if not header:
            raise FileProcessingError("File appears to be empty or corrupted")

        # Basic file signature validation
        if mime_type == "application/pdf":
            if not header.startswith(b"%PDF"):
                raise FileProcessingError("Invalid PDF file: missing PDF header")

        elif mime_type in ("image/png", "image/jpeg", "image/jpg"):
            # Check for common image signatures
            if mime_type == "image/png" and not header.startswith(b"\x89PNG"):
                raise FileProcessingError("Invalid PNG file: missing PNG signature")
            elif mime_type in ("image/jpeg", "image/jpg"):
                if not header.startswith(b"\xFF\xD8\xFF"):
                    raise FileProcessingError("Invalid JPEG file: missing JPEG signature")

    except OSError as e:
        raise FileProcessingError(
            f"Error reading file content: {str(e)}",
            details={"error": str(e)}
        ) from e


def validate_upload_file(
    file,
    filename: str,
    file_size: int,
    content_type: str
) -> tuple[str, str]:
    """
    Comprehensive validation for uploaded files.

    Args:
        file: FastAPI UploadFile object
        filename: Original filename
        file_size: Size of the file in bytes
        content_type: MIME type from request

    Returns:
        Tuple[str, str]: Validated (filename, mime_type)

    Raises:
        ValidationError: If any validation fails
        FileProcessingError: If file content validation fails
    """
    # Validate file size
    validate_file_size(file_size)

    # Validate MIME type
    validate_mime_type(content_type)

    # Validate file extension
    validate_file_extension(filename)

    # Validate file content
    validate_file_content(file.file, content_type)

    # Sanitize filename
    safe_filename = _sanitize_filename(filename)

    return safe_filename, content_type


def _sanitize_filename(filename: str) -> str:
    """
    Sanitize filename to prevent path traversal and other issues.

    Args:
        filename: Original filename

    Returns:
        str: Sanitized filename
    """
    # Remove path components
    filename = os.path.basename(filename)

    # Remove potentially dangerous characters
    # Keep only alphanumeric, dots, hyphens, and underscores
    safe_chars = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-_")
    filename = "".join(c for c in filename if c in safe_chars)

    # Ensure filename is not empty and has an extension
    if not filename or "." not in filename:
        raise ValidationError("Invalid filename: must have a valid extension")

    return filename


def get_file_type_info(mime_type: str) -> dict:
    """
    Get file type information for a given MIME type.

    Args:
        mime_type: MIME type string

    Returns:
        dict: File type information including category and extensions
    """
    type_info = {
        "application/pdf": {
            "category": "document",
            "extensions": [".pdf"],
            "description": "PDF document"
        },
        "image/png": {
            "category": "image",
            "extensions": [".png"],
            "description": "PNG image"
        },
        "image/jpeg": {
            "category": "image",
            "extensions": [".jpg", ".jpeg"],
            "description": "JPEG image"
        },
        "image/jpg": {
            "category": "image",
            "extensions": [".jpg", ".jpeg"],
            "description": "JPEG image"
        }
    }

    return type_info.get(mime_type, {
        "category": "unknown",
        "extensions": [],
        "description": "Unknown file type"
    })


def is_image_file(mime_type: str) -> bool:
    """
    Check if the MIME type represents an image file.

    Args:
        mime_type: MIME type string

    Returns:
        bool: True if the file is an image
    """
    return mime_type in ("image/png", "image/jpeg", "image/jpg")


def is_pdf_file(mime_type: str) -> bool:
    """
    Check if the MIME type represents a PDF file.

    Args:
        mime_type: MIME type string

    Returns:
        bool: True if the file is a PDF
    """
    return mime_type == "application/pdf"
