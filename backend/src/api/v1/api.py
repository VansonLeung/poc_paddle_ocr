"""
API router configuration for version 1 endpoints.
Combines all API routers into a single router for the application.
"""

from fastapi import APIRouter

from src.api.v1.endpoints import documents, health, results

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(
    health.router,
    prefix="/health",
    tags=["health"]
)
api_router.include_router(
    documents.router,
    prefix="/documents",
    tags=["documents"]
)
api_router.include_router(
    results.router,
    prefix="/results",
    tags=["results"]
)
