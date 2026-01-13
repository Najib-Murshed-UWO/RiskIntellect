"""Service for handling file uploads."""
import uuid
import os
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime
from fastapi import UploadFile

from app.database.connection import get_db
from app.schemas.upload import UploadResponse


class UploadService:
    """Handles file upload operations."""
    
    UPLOAD_DIR = Path("uploads")
    
    def __init__(self):
        """Initialize upload service."""
        self.db = get_db()
        self.UPLOAD_DIR.mkdir(exist_ok=True)
    
    async def upload_file(
        self,
        file: UploadFile,
        metadata: Optional[Dict[str, Any]] = None
    ) -> UploadResponse:
        """Upload and store a file.
        
        Args:
            file: Uploaded file object
            metadata: Optional metadata
            
        Returns:
            UploadResponse with file information
        """
        # Generate unique file ID
        file_id = str(uuid.uuid4())
        
        # Determine file type
        file_extension = Path(file.filename).suffix.lower()
        file_type = self._detect_file_type(file_extension)
        
        # Save file
        file_path = self.UPLOAD_DIR / f"{file_id}{file_extension}"
        content = await file.read()
        file_size = len(content)
        
        with open(file_path, "wb") as f:
            f.write(content)
        
        # Store file metadata in database
        self._store_file_metadata(file_id, file.filename, file_type, file_size, metadata)
        
        return UploadResponse(
            file_id=file_id,
            filename=file.filename,
            file_size=file_size,
            file_type=file_type,
            status="uploaded",
            uploaded_at=datetime.now(),
            metadata=metadata or {}
        )
    
    def _detect_file_type(self, extension: str) -> str:
        """Detect file type from extension."""
        type_mapping = {
            ".csv": "csv",
            ".json": "json",
            ".txt": "txt",
            ".pdf": "pdf",
            ".xlsx": "excel",
            ".xls": "excel"
        }
        return type_mapping.get(extension, "unknown")
    
    def _store_file_metadata(
        self,
        file_id: str,
        filename: str,
        file_type: str,
        file_size: int,
        metadata: Optional[Dict[str, Any]]
    ):
        """Store file metadata in database."""
        # TODO: Implement database storage
        # For now, this is a placeholder
        pass
    
    def get_file_path(self, file_id: str) -> Optional[Path]:
        """Get file path by ID."""
        # Search for file with this ID
        for file_path in self.UPLOAD_DIR.glob(f"{file_id}.*"):
            return file_path
        return None
    
    def read_file_content(self, file_id: str) -> Optional[str]:
        """Read file content as text."""
        file_path = self.get_file_path(file_id)
        if file_path and file_path.exists():
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        return None
