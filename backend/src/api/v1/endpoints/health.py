"""
Health check endpoints for API monitoring.
"""

from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def health_check():
    """
    Basic health check endpoint.

    Returns:
        dict: Health status information
    """
    return {
        "status": "healthy",
        "service": "paddle-ocr-vl-poc",
        "version": "1.0.0"
    }


@router.get("/detailed")
async def detailed_health_check():
    """
    Detailed health check with component status.

    Returns:
        dict: Detailed health status including database connectivity
    """
    # TODO: Add database connectivity check
    # TODO: Add PaddleOCR availability check

    return {
        "status": "healthy",
        "service": "paddle-ocr-vl-poc",
        "version": "1.0.0",
        "components": {
            "database": "unknown",  # Will be implemented later
            "paddleocr": "unknown",  # Will be implemented later
        }
    }
