"""TestSession model for document processing sessions."""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Float, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..core.database import Base

if TYPE_CHECKING:
    from .document import Document  # noqa: F401
    from .ocr_result import OCRResult  # noqa: F401
    from .vl_result import VLResult  # noqa: F401


class SessionStatus(str, Enum):
    """Enumeration of possible test session statuses."""
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    PARTIAL = "partial"
    FAILED = "failed"


class TestSession(Base):
    """Represents a document processing session with OCR and VL results."""

    __tablename__ = "test_sessions"

    # Primary key
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    # Foreign key to document
    document_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("documents.id", ondelete="CASCADE"),
        nullable=False
    )

    # Status and timing
    status: Mapped[SessionStatus] = mapped_column(
        String(20),
        nullable=False,
        default=SessionStatus.QUEUED
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    total_duration: Mapped[float | None] = mapped_column(Float)

    # Error handling
    error_message: Mapped[str | None] = mapped_column(Text)

    # Relationships
    document: Mapped[Document] = relationship("Document", backref="sessions")
    ocr_result: Mapped[OCRResult | None] = relationship(
        "OCRResult",
        backref="session",
        uselist=False,
        cascade="all, delete-orphan"
    )
    vl_result: Mapped[VLResult | None] = relationship(
        "VLResult",
        backref="session",
        uselist=False,
        cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        """String representation of the test session."""
        return f"<TestSession(id={self.id}, status={self.status.value})>"

    @property
    def is_completed(self) -> bool:
        """Check if session processing is complete."""
        return self.status in [SessionStatus.COMPLETED, SessionStatus.PARTIAL, SessionStatus.FAILED]

    @property
    def has_error(self) -> bool:
        """Check if session has any errors."""
        return self.status in [SessionStatus.PARTIAL, SessionStatus.FAILED]

    @property
    def ocr_success(self) -> bool:
        """Check if OCR processing succeeded."""
        return self.ocr_result is not None and self.ocr_result.error is None

    @property
    def vl_success(self) -> bool:
        """Check if VL processing succeeded."""
        return self.vl_result is not None and self.vl_result.error is None

    def calculate_duration(self) -> None:
        """Calculate total duration from start and completion times."""
        if self.started_at and self.completed_at:
            self.total_duration = (self.completed_at - self.started_at).total_seconds()

    def to_dict(self) -> dict:
        """Convert to dictionary representation."""
        return {
            "session_id": self.id,
            "document_id": self.document_id,
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "total_duration": self.total_duration,
            "error_message": self.error_message,
        }
