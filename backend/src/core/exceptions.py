"""
Custom exception classes and handlers for the Paddle OCR/VL POC API.
"""

from typing import Any

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel


class APIException(HTTPException):
    """
    Base exception class for API errors.

    Provides structured error responses with error codes and details.
    """

    def __init__(
        self,
        status_code: int,
        error_code: str,
        message: str,
        details: dict[str, Any] | None = None
    ):
        self.error_code = error_code
        self.details = details or {}

        super().__init__(
            status_code=status_code,
            detail={
                "error_code": error_code,
                "message": message,
                "details": self.details
            }
        )


class ValidationError(APIException):
    """Exception raised for validation errors."""

    def __init__(self, message: str, details: dict[str, Any] | None = None):
        super().__init__(
            status_code=400,
            error_code="VALIDATION_ERROR",
            message=message,
            details=details
        )


class FileProcessingError(APIException):
    """Exception raised for file processing errors."""

    def __init__(self, message: str, details: dict[str, Any] | None = None):
        super().__init__(
            status_code=400,
            error_code="FILE_PROCESSING_ERROR",
            message=message,
            details=details
        )


class ProcessingTimeoutError(APIException):
    """Exception raised when processing times out."""

    def __init__(self, message: str = "Processing timeout", details: dict[str, Any] | None = None):
        super().__init__(
            status_code=408,
            error_code="PROCESSING_TIMEOUT",
            message=message,
            details=details
        )


class ResourceNotFoundError(APIException):
    """Exception raised when a requested resource is not found."""

    def __init__(self, resource_type: str, resource_id: str):
        super().__init__(
            status_code=404,
            error_code="RESOURCE_NOT_FOUND",
            message=f"{resource_type} with ID '{resource_id}' not found",
            details={"resource_type": resource_type, "resource_id": resource_id}
        )


class DatabaseError(APIException):
    """Exception raised for database-related errors."""

    def __init__(self, message: str, details: dict[str, Any] | None = None):
        super().__init__(
            status_code=500,
            error_code="DATABASE_ERROR",
            message=message,
            details=details
        )


class OCRProcessingError(APIException):
    """Exception raised for OCR processing errors."""

    def __init__(self, message: str, details: dict[str, Any] | None = None):
        super().__init__(
            status_code=500,
            error_code="OCR_PROCESSING_ERROR",
            message=message,
            details=details
        )


class VLProcessingError(APIException):
    """Exception raised for VL processing errors."""

    def __init__(self, message: str, details: dict[str, Any] | None = None):
        super().__init__(
            status_code=500,
            error_code="VL_PROCESSING_ERROR",
            message=message,
            details=details
        )


class ErrorResponse(BaseModel):
    """Standard error response model."""
    error_code: str
    message: str
    details: dict[str, Any]


async def api_exception_handler(request: Request, exc: APIException) -> JSONResponse:
    """
    Handler for custom API exceptions.

    Returns a structured JSON error response.
    """
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error_code": exc.error_code,
            "message": exc.detail["message"],
            "details": exc.detail["details"]
        }
    )


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """
    Handler for standard FastAPI HTTP exceptions.

    Converts to structured JSON error response.
    """
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error_code": "HTTP_EXCEPTION",
            "message": exc.detail,
            "details": {}
        }
    )


async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Handler for unexpected exceptions.

    Returns a generic error response without exposing internal details.
    """
    # TODO: Log the actual exception details for debugging
    return JSONResponse(
        status_code=500,
        content={
            "error_code": "INTERNAL_SERVER_ERROR",
            "message": "An unexpected error occurred",
            "details": {}
        }
    )
