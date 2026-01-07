"""
Document service for database operations related to documents and sessions.
"""

from datetime import datetime

from sqlalchemy.orm import Session

from src.core.exceptions import ResourceNotFoundError
from src.models.document import Document
from src.models.test_session import SessionStatus, TestSession


class DocumentService:
    """Service for document-related database operations."""

    @staticmethod
    def create_document(
        db: Session,
        filename: str,
        file_path: str,
        file_size: int,
        mime_type: str
    ) -> Document:
        """
        Create a new document record in the database.

        Args:
            db: Database session
            filename: Original filename
            file_path: Relative file path
            file_size: File size in bytes
            mime_type: MIME type

        Returns:
            Document: Created document instance
        """
        document = Document(
            filename=filename,
            file_path=file_path,
            file_size=file_size,
            mime_type=mime_type
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        return document

    @staticmethod
    def get_document_by_id(db: Session, document_id: str) -> Document:
        """
        Get a document by ID.

        Args:
            db: Database session
            document_id: Document ID

        Returns:
            Document: Document instance

        Raises:
            ResourceNotFoundError: If document not found
        """
        document = db.query(Document).filter(Document.id == document_id).first()
        if not document:
            raise ResourceNotFoundError("Document", document_id)
        return document

    @staticmethod
    def create_test_session(
        db: Session,
        document_id: str
    ) -> TestSession:
        """
        Create a new test session for document processing.

        Args:
            db: Database session
            document_id: Associated document ID

        Returns:
            TestSession: Created test session instance
        """
        session = TestSession(
            document_id=document_id,
            status=SessionStatus.QUEUED,
            ocr_status="pending",
            vl_status="pending"
        )

        db.add(session)
        db.commit()
        db.refresh(session)

        return session

    @staticmethod
    def get_session_by_id(db: Session, session_id: str) -> TestSession:
        """
        Get a test session by ID.

        Args:
            db: Database session
            session_id: Session ID

        Returns:
            TestSession: Test session instance

        Raises:
            ResourceNotFoundError: If session not found
        """
        session = db.query(TestSession).filter(TestSession.id == session_id).first()
        if not session:
            raise ResourceNotFoundError("TestSession", session_id)
        return session

    @staticmethod
    def update_session_status(
        db: Session,
        session_id: str,
        status: SessionStatus,
        started_at: datetime | None = None,
        completed_at: datetime | None = None,
        error_message: str | None = None
    ) -> TestSession:
        """
        Update test session status and timestamps.

        Args:
            db: Database session
            session_id: Session ID
            status: New status
            started_at: Start timestamp (optional)
            completed_at: Completion timestamp (optional)
            error_message: Error message (optional)

        Returns:
            TestSession: Updated test session instance

        Raises:
            ResourceNotFoundError: If session not found
        """
        session = DocumentService.get_session_by_id(db, session_id)

        session.status = status
        if started_at:
            session.started_at = started_at
        if completed_at:
            session.completed_at = completed_at
        if error_message:
            session.error_message = error_message

        db.commit()
        db.refresh(session)

        return session

    @staticmethod
    def get_sessions_by_document(
        db: Session,
        document_id: str,
        limit: int = 50,
        offset: int = 0
    ) -> list[TestSession]:
        """
        Get all test sessions for a document.

        Args:
            db: Database session
            document_id: Document ID
            limit: Maximum number of sessions to return
            offset: Number of sessions to skip

        Returns:
            list[TestSession]: List of test sessions
        """
        return (
            db.query(TestSession)
            .filter(TestSession.document_id == document_id)
            .order_by(TestSession.created_at.desc())
            .limit(limit)
            .offset(offset)
            .all()
        )

    @staticmethod
    def get_recent_sessions(
        db: Session,
        limit: int = 50,
        offset: int = 0
    ) -> list[TestSession]:
        """
        Get recent test sessions across all documents.

        Args:
            db: Database session
            limit: Maximum number of sessions to return
            offset: Number of sessions to skip

        Returns:
            list[TestSession]: List of recent test sessions
        """
        return (
            db.query(TestSession)
            .order_by(TestSession.created_at.desc())
            .limit(limit)
            .offset(offset)
            .all()
        )
