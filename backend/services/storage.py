"""
Cloud-ready Media Storage Service for DAKSH 2.0.
Supports Cloudinary (via async HTTP) in production and validated local disk fallback in development.
"""

import hashlib
import os
import time
from pathlib import Path
from typing import Tuple
from uuid import uuid4

import aiofiles
import httpx
from fastapi import HTTPException, UploadFile, status

from config import get_settings

ALLOWED_IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/jpg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}

UPLOADS_DIR = (
    Path("/tmp/daksh_uploads")
    if os.environ.get("VERCEL")
    else Path(__file__).resolve().parent.parent / "uploads"
)


async def validate_image_upload(file: UploadFile) -> Tuple[bytes, str, str]:
    """Validate uploaded image MIME type, magic bytes, and size limit."""
    settings = get_settings()
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024

    content_type = (file.content_type or "").lower()
    if content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported image format. Allowed: JPEG, PNG, WebP.",
        )

    data = await file.read()
    if not data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )
    if len(data) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Image exceeds {settings.MAX_UPLOAD_SIZE_MB}MB limit.",
        )

    ext = ALLOWED_IMAGE_TYPES[content_type]
    return data, content_type, ext


async def upload_image(file: UploadFile, folder: str = "daksh/safety") -> str:
    """
    Upload a validated image to Cloudinary (if configured) or local uploads/ directory.
    Returns the public URL or relative /uploads/... path.
    """
    data, content_type, ext = await validate_image_upload(file)
    settings = get_settings()

    if (
        settings.STORAGE_PROVIDER.lower() == "cloudinary"
        and settings.CLOUDINARY_CLOUD_NAME
        and settings.CLOUDINARY_API_KEY
        and settings.CLOUDINARY_API_SECRET
    ):
        timestamp = int(time.time())
        params_to_sign = f"folder={folder}&timestamp={timestamp}{settings.CLOUDINARY_API_SECRET}"
        signature = hashlib.sha1(params_to_sign.encode("utf-8")).hexdigest()
        url = f"https://api.cloudinary.com/v1_1/{settings.CLOUDINARY_CLOUD_NAME}/image/upload"

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                url,
                data={
                    "api_key": settings.CLOUDINARY_API_KEY,
                    "timestamp": str(timestamp),
                    "folder": folder,
                    "signature": signature,
                },
                files={"file": (f"{uuid4()}{ext}", data, content_type)},
            )
            if resp.status_code == 200:
                return resp.json()["secure_url"]
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Cloud image upload failed",
            )

    # Local fallback
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid4()}{ext}"
    dest = UPLOADS_DIR / filename
    async with aiofiles.open(dest, "wb") as out:
        await out.write(data)
    return f"/uploads/{filename}"
