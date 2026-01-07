"""Document model for uploaded files."""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from ..core.database import Base


class Document(Base):
    """Represents an uploaded document."""

    __tablename__ = "documents"

    # Primary key
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    # File metadata
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(512), nullable=False, unique=True)
    file_size: Mapped[int] = mapped_column(Integer, nullable=False)
    mime_type: Mapped[str] = mapped_column(String(50), nullable=False)

    # Timestamps
    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    # Integrity
    checksum: Mapped[str] = mapped_column(String(64), nullable=False)

    def __repr__(self) -> str:
        """String representation of the document."""
        return f"<Document(id={self.id}, filename={self.filename})>"

    @property
    def is_image(self) -> bool:
        """Check if document is an image."""
        return self.mime_type.startswith("image/")

    @property
    def is_pdf(self) -> bool:
        """Check if document is a PDF."""
        return self.mime_type == "application/pdf"

    @property
    def file_extension(self) -> str:
        """Get file extension from filename."""
        return self.filename.split(".")[-1].lower() if "." in self.filename else ""

    def to_dict(self) -> dict:
        """Convert to dictionary representation."""
        return {
            "document_id": self.id,
            "filename": self.filename,
            "file_size": self.file_size,
            "mime_type": self.mime_type,
            "uploaded_at": self.uploaded_at.isoformat(),
        }
