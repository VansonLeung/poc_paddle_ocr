"""VLResult model for PaddleOCR VL processing results."""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from ..core.database import Base


class VLResult(Base):
    """Represents VL processing results from PaddleOCR VL."""

    __tablename__ = "vl_results"

    # Primary key and foreign key
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )
    session_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("test_sessions.id", ondelete="CASCADE"),
        nullable=False,
        unique=True
    )

    # Processing results
    processing_time: Mapped[float | None] = mapped_column(Float)
    extracted_text: Mapped[str | None] = mapped_column(Text)
    structured_data: Mapped[str | None] = mapped_column(Text)  # JSON as text
    confidence_score: Mapped[float | None] = mapped_column(Float)
    character_count: Mapped[int | None] = mapped_column(Integer)
    table_count: Mapped[int | None] = mapped_column(Integer)
    image_count: Mapped[int | None] = mapped_column(Integer)

    # Error handling
    error: Mapped[str | None] = mapped_column(Text)

    # Metadata
    engine_version: Mapped[str] = mapped_column(String(50), nullable=False)
    processed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    def __repr__(self) -> str:
        """String representation of the VL result."""
        return f"<VLResult(id={self.id}, session_id={self.session_id})>"

    @property
    def is_success(self) -> bool:
        """Check if VL processing succeeded."""
        return self.error is None

    @property
    def structured_data_parsed(self) -> dict[str, any] | None:
        """Get structured data as parsed JSON."""
        if self.structured_data:
            try:
                import json
                return json.loads(self.structured_data)
            except (json.JSONDecodeError, TypeError):
                return None
        return None

    @structured_data_parsed.setter
    def structured_data_parsed(self, value: dict[str, any] | None) -> None:
        """Set structured data from parsed JSON."""
        if value is not None:
            import json
            self.structured_data = json.dumps(value, default=str)
        else:
            self.structured_data = None

    def to_dict(self) -> dict[str, any]:
        """Convert to dictionary representation."""
        return {
            "processing_time": self.processing_time,
            "extracted_text": self.extracted_text,
            "structured_data": self.structured_data_parsed,
            "confidence_score": self.confidence_score,
            "character_count": self.character_count,
            "table_count": self.table_count,
            "image_count": self.image_count,
            "error": self.error,
            "engine_version": self.engine_version,
        }
