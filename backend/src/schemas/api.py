"""
Pydantic models for API request/response validation.
Defines structured data models for all API endpoints.
"""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class BaseResponse(BaseModel):
    """Base response model with common fields."""

    model_config = ConfigDict(from_attributes=True)

    id: str = Field(..., description="Unique identifier")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")


class DocumentResponse(BaseResponse):
    """Response model for document information."""

    filename: str = Field(..., description="Original filename")
    file_path: str = Field(..., description="Internal file path")
    file_size: int = Field(..., description="File size in bytes")
    mime_type: str = Field(..., description="MIME type")
    status: str = Field(..., description="Document status")


class UploadResponse(BaseModel):
    """Response model for file upload."""

    message: str = Field(..., description="Success message")
    document_id: str = Field(..., description="Uploaded document ID")
    session_id: str = Field(..., description="Processing session ID")
    status: str = Field("processing", description="Initial processing status")


from enum import Enum


class SessionStatus(str, Enum):
    """Enumeration of possible session statuses."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class OCRStatus(str, Enum):
    """Enumeration of possible OCR processing statuses."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class VLStatus(str, Enum):
    """Enumeration of possible VL processing statuses."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class ProcessingResult(BaseModel):
    """Base model for processing results."""

    status: str = Field(..., description="Processing status")
    processing_time: float = Field(..., description="Processing time in seconds")
    structured_data: dict[str, Any] = Field(default_factory=dict, description="Structured processing results")


class OCRResult(ProcessingResult):
    """OCR processing result model."""

    pass  # Inherits all fields from ProcessingResult


class VLResult(ProcessingResult):
    """VL processing result model."""

    table_count: int = Field(..., description="Number of tables detected")
    image_count: int = Field(..., description="Number of images detected")


class SessionResponse(BaseResponse):
    """Response model for test session information."""

    document_id: str = Field(..., description="Associated document ID")
    status: SessionStatus = Field(..., description="Overall session status")
    ocr_status: OCRStatus = Field(..., description="OCR processing status")
    vl_status: VLStatus = Field(..., description="VL processing status")
    started_at: datetime | None = Field(None, description="Session start timestamp")
    completed_at: datetime | None = Field(None, description="Session completion timestamp")
    error_message: str | None = Field(None, description="Error message if failed")
    ocr_result: OCRResult | None = Field(None, description="OCR processing results")
    vl_result: VLResult | None = Field(None, description="VL processing results")


class SessionSummary(BaseModel):
    """Summary model for session listings."""

    session_id: str = Field(..., description="Session identifier")
    document_id: str = Field(..., description="Document identifier")
    status: SessionStatus = Field(..., description="Session status")
    ocr_status: OCRStatus = Field(..., description="OCR status")
    vl_status: VLStatus = Field(..., description="VL status")
    total_processing_time: float | None = Field(None, description="Total processing time")
    created_at: datetime = Field(..., description="Creation timestamp")


class HealthResponse(BaseModel):
    """Response model for health check endpoint."""

    status: str = Field(..., description="Service health status")
    service: str = Field(..., description="Service name")
    version: str = Field(..., description="Service version")
    components: dict[str, str] = Field(default_factory=dict, description="Component health statuses")


class ErrorDetail(BaseModel):
    """Model for error details in error responses."""

    error_code: str = Field(..., description="Error code")
    message: str = Field(..., description="Error message")
    details: dict[str, Any] = Field(default_factory=dict, description="Additional error details")


class PerformanceMetrics(BaseModel):
    """Model for performance metrics."""

    ocr_processing_time: float = Field(..., description="OCR processing time in seconds")
    vl_processing_time: float = Field(..., description="VL processing time in seconds")
    total_processing_time: float = Field(..., description="Total processing time in seconds")
    file_size: int = Field(..., description="Processed file size in bytes")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Metrics timestamp")


class ProcessingStats(BaseModel):
    """Statistics for processing operations."""

    total_sessions: int = Field(..., description="Total number of sessions")
    completed_sessions: int = Field(..., description="Number of completed sessions")
    failed_sessions: int = Field(..., description="Number of failed sessions")
    average_processing_time: float = Field(..., description="Average processing time in seconds")
    average_file_size: float = Field(..., description="Average file size in bytes")


# Request models for input validation
class UploadRequest(BaseModel):
    """Request model for file upload (metadata only, file handled separately)."""

    filename: str = Field(..., description="Original filename")
    content_type: str = Field(..., description="MIME type")


class PaginationParams(BaseModel):
    """Parameters for paginated requests."""

    limit: int = Field(50, ge=1, le=100, description="Maximum number of items to return")
    offset: int = Field(0, ge=0, description="Number of items to skip")
