"""
OCR processing service for PaddleOCR integration.
"""

import json
import time
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from src.core.config import settings
from src.core.exceptions import OCRProcessingError
from src.models.ocr_result import OCRResult
from src.models.test_session import SessionStatus, TestSession


class OCRProcessingService:
    """Service for OCR processing using PaddleOCR."""

    def __init__(self):
        """Initialize the OCR service."""
        self._paddle_ocr = None
        self._initialized = False

    def _initialize_paddle_ocr(self):
        """Initialize PaddleOCR engine if not already done."""
        if self._initialized:
            return

        try:
            from paddleocr import PaddleOCR
            # Initialize with English language support
            # Note: PaddleOCR version 3.3.1+ has simplified parameters
            self._paddle_ocr = PaddleOCR(
                use_angle_cls=True,
                lang='en'
            )
            self._initialized = True
        except ImportError as e:
            raise OCRProcessingError(f"PaddleOCR not available: {e}") from e
        except Exception as e:
            raise OCRProcessingError(f"Failed to initialize PaddleOCR: {e}") from e

    def process_document(
        self,
        session: TestSession,
        db: Session
    ) -> OCRResult:
        """
        Process a document using PaddleOCR.

        Args:
            session: Test session containing document info
            db: Database session

        Returns:
            OCRResult: OCR processing results

        Raises:
            OCRProcessingError: If OCR processing fails
        """
        start_time = time.time()

        try:
            # Initialize PaddleOCR if needed
            self._initialize_paddle_ocr()

            # Get full file path
            file_path = Path(settings.DATA_DIR) / session.document.file_path

            if not file_path.exists():
                raise OCRProcessingError(f"Document file not found: {file_path}")

            # Process the document based on file type
            ocr_data = self._process_file(file_path)

            # Calculate processing time
            processing_time = time.time() - start_time

            # Create OCR result
            ocr_result = OCRResult(
                session_id=session.id,
                processing_time=processing_time,
                extracted_text=ocr_data.get('text'),
                structured_data=json.dumps(ocr_data.get('structured_data', {})),
                confidence_score=ocr_data.get('confidence'),
                character_count=len(ocr_data.get('text', '')),
                engine_version=self._get_engine_version(),
                error=None
            )

            # Save to database
            db.add(ocr_result)
            db.commit()
            db.refresh(ocr_result)

            # Update session status
            session.status = SessionStatus.COMPLETED
            session.completed_at = ocr_result.processed_at
            session.total_duration = processing_time
            db.commit()

            return ocr_result

        except Exception as e:
            # Handle processing errors
            error_msg = str(e)
            processing_time = time.time() - start_time

            # Create error result
            ocr_result = OCRResult(
                session_id=session.id,
                processing_time=processing_time,
                extracted_text=None,
                structured_data=None,
                confidence_score=None,
                character_count=None,
                engine_version=self._get_engine_version(),
                error=error_msg
            )

            # Save error result
            db.add(ocr_result)

            # Update session status
            session.status = SessionStatus.FAILED
            session.error_message = error_msg
            session.completed_at = ocr_result.processed_at
            session.total_duration = processing_time

            db.commit()
            db.refresh(ocr_result)

            raise OCRProcessingError(f"OCR processing failed: {error_msg}") from e

    def _process_file(self, file_path: Path) -> dict[str, Any]:
        """
        Process a file using PaddleOCR.

        Args:
            file_path: Path to the file to process

        Returns:
            Dict containing OCR results
        """
        if not self._paddle_ocr:
            raise OCRProcessingError("PaddleOCR not initialized")

        try:
            # Convert Path to string for PaddleOCR
            file_str = str(file_path)

            # Run OCR
            results = self._paddle_ocr.ocr(file_str, cls=True)

            if not results or not results[0]:
                return {
                    'text': '',
                    'structured_data': [],
                    'confidence': 0.0
                }

            # Process results
            all_text = []
            structured_data = []
            total_confidence = 0.0
            text_count = 0

            for line in results[0]:
                if len(line) >= 2:
                    text = line[1][0]  # Extracted text
                    confidence = line[1][1]  # Confidence score

                    all_text.append(text)
                    structured_data.append({
                        'text': text,
                        'confidence': confidence,
                        'bbox': line[0]  # Bounding box coordinates
                    })

                    total_confidence += confidence
                    text_count += 1

            # Calculate average confidence
            avg_confidence = total_confidence / text_count if text_count > 0 else 0.0

            return {
                'text': '\n'.join(all_text),
                'structured_data': structured_data,
                'confidence': avg_confidence
            }

        except Exception as e:
            raise OCRProcessingError(f"File processing failed: {e}") from e

    def _get_engine_version(self) -> str:
        """Get the PaddleOCR engine version."""
        try:
            import paddleocr
            return f"paddleocr-{paddleocr.__version__}"
        except Exception:
            return "paddleocr-unknown"

    def get_processing_status(self, session_id: str, db: Session) -> dict[str, Any] | None:
        """
        Get OCR processing status for a session.

        Args:
            session_id: Session ID
            db: Database session

        Returns:
            Dict with status information or None if not found
        """
        ocr_result = db.query(OCRResult).filter(
            OCRResult.session_id == session_id
        ).first()

        if not ocr_result:
            return None

        return {
            'session_id': session_id,
            'status': 'completed' if not ocr_result.error else 'failed',
            'processing_time': ocr_result.processing_time,
            'confidence_score': ocr_result.confidence_score,
            'character_count': ocr_result.character_count,
            'error': ocr_result.error,
            'processed_at': ocr_result.processed_at.isoformat() if ocr_result.processed_at else None
        }
