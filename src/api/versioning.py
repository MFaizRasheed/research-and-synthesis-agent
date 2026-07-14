"""API Versioning utilities."""

from typing import Dict, List, Optional
from fastapi import APIRouter, FastAPI, Request
from fastapi.responses import JSONResponse
from loguru import logger


# Simple version info - no complex class needed for MVP
API_VERSIONS = [
    {"version": "v1", "status": "current", "endpoints": ["/research", "/health", "/ws"]},
]


def list_api_versions():
    """List available API versions."""
    return {
        "current_version": "v1",
        "versions": API_VERSIONS
    }


def deprecated_response(message: str = "This endpoint is deprecated"):
    """Create a deprecation warning response."""
    return JSONResponse(
        content={"warning": message, "status": "deprecated"},
        status_code=410,
        headers={"Deprecation": "true", "Link": "</api/v2/path>; rel=\"successor-version\""}
    )


def version_check(request: Request) -> str:
    """Extract version from request."""
    # Check header first
    accept = request.headers.get("Accept", "")
    if "version=" in accept:
        match = accept.split("version=")
        if len(match) > 1:
            return match[1].split(";")[0].strip()

    # Check URL path
    path = request.url.path
    if "/v1/" in path:
        return "1"
    elif "/v2/" in path:
        return "2"

    return "1"  # Default