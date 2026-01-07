"""
Document management endpoints for file upload and processing.
"""

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from src.core.database import get_db
from src.core.file_validation import validate_upload_file
from src.schemas.api import DocumentResponse, PaginationParams, UploadResponse
from src.services.document_service import DocumentService
from src.services.file_service import FileService

router = APIRouter()


@router.post("/upload", response_model=UploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> UploadResponse:
    """
    Upload a document for OCR/VL processing.

    Args:
        file: The uploaded file (PDF, PNG, JPG, JPEG)
        db: Database session dependency

    Returns:
        UploadResponse: Upload confirmation with document ID and processing status

    Raises:
        ValidationError: If file validation fails
    """
    # Validate the uploaded file
    safe_filename, mime_type = validate_upload_file(
        file=file,
        filename=file.filename,
        file_size=file.size,
        content_type=file.content_type
    )

    # Save the file to disk
    relative_path, full_path = FileService.save_upload_file(
        file.file,
        safe_filename,
        mime_type
    )

    # Create document record in database
    document = DocumentService.create_document(
        db=db,
        filename=file.filename,  # Original filename
        file_path=relative_path,
        file_size=file.size,
        mime_type=mime_type
    )

    # Create test session for processing
    session = DocumentService.create_test_session(
        db=db,
        document_id=document.id
    )

    # TODO: Trigger background processing task here
    # This will be implemented in T030: Create background task processing

    return UploadResponse(
        message="Document uploaded successfully",
        document_id=document.id,
        session_id=session.id,
        status="processing"
    )


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: str,
    db: Session = Depends(get_db),
) -> DocumentResponse:
    """
    Get document information by ID.

    Args:
        document_id: The document identifier
        db: Database session dependency

    Returns:
        DocumentResponse: Document metadata and status
    """
    document = DocumentService.get_document_by_id(db, document_id)

    return DocumentResponse.model_validate(document)


@router.get("/", response_model=list[DocumentResponse])
async def list_documents(
    params: PaginationParams = Depends(),
    db: Session = Depends(get_db),
) -> list[DocumentResponse]:
    """
    List all uploaded documents.

    Args:
        params: Pagination parameters
        db: Database session dependency

    Returns:
        list[DocumentResponse]: List of document summaries
    """
    # For now, get recent sessions and extract documents
    # TODO: Implement direct document listing with pagination
    sessions = DocumentService.get_recent_sessions(
        db=db,
        limit=params.limit,
        offset=params.offset
    )

    # Extract unique documents from sessions
    document_ids = set()
    documents = []

    for session in sessions:
        if session.document_id not in document_ids:
            document_ids.add(session.document_id)
            documents.append(session.document)

    return [DocumentResponse.model_validate(doc) for doc in documents]
