from typing import List, Optional, BinaryIO
from uuid import UUID
import io
from datetime import datetime
from supabase import Client

from app.models.document import Document, DocumentCreate, DocumentUpdate, DocumentChunk

class DocumentService:
    def __init__(self, supabase: Client):
        self.supabase = supabase
        self.bucket_name = "documents"

    async def upload_document(
        self,
        file: BinaryIO,
        filename: str,
        knowledge_base_id: UUID,
        uploaded_by: Optional[UUID] = None,
    ) -> Document:
        """Upload document to Supabase Storage and create database record"""
        
        # Upload to Supabase Storage
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        storage_path = f"{knowledge_base_id}/{timestamp}_{filename}"
        
        file_bytes = file.read()
        self.supabase.storage.from_(self.bucket_name).upload(
            storage_path,
            file_bytes,
            file_options={"content-type": self._get_content_type(filename)}
        )
        
        # Get file size
        file_size = len(file_bytes)
        
        # Determine file type
        file_type = filename.split('.')[-1].lower()
        
        # Create document record
        doc_data = {
            "knowledge_base_id": str(knowledge_base_id),
            "title": filename,
            "file_type": file_type,
            "storage_path": storage_path,
            "status": "pending",
            "metadata": {
                "file_size": file_size,
                "original_filename": filename,
            }
        }
        
        if uploaded_by:
            doc_data["uploaded_by"] = str(uploaded_by)
        
        response = self.supabase.table("documents").insert(doc_data).execute()
        return Document(**response.data[0])

    async def get_document(self, document_id: UUID) -> Optional[Document]:
        """Get document by ID"""
        response = (
            self.supabase.table("documents")
            .select("*")
            .eq("id", str(document_id))
            .execute()
        )
        if response.data:
            return Document(**response.data[0])
        return None

    async def list_documents(
        self,
        knowledge_base_id: Optional[UUID] = None,
        status: Optional[str] = None,
        skip: int = 0,
        limit: int = 50,
    ) -> List[Document]:
        """List documents with filters"""
        query = self.supabase.table("documents").select("*")
        
        if knowledge_base_id:
            query = query.eq("knowledge_base_id", str(knowledge_base_id))
        
        if status:
            query = query.eq("status", status)
        
        response = (
            query.order("created_at", desc=True)
            .range(skip, skip + limit - 1)
            .execute()
        )
        return [Document(**doc) for doc in response.data]

    async def update_document_status(
        self, document_id: UUID, status: str, error_message: Optional[str] = None
    ) -> Optional[Document]:
        """Update document processing status"""
        update_data = {"status": status}
        if error_message:
            update_data["error_message"] = error_message
        
        response = (
            self.supabase.table("documents")
            .update(update_data)
            .eq("id", str(document_id))
            .execute()
        )
        if response.data:
            return Document(**response.data[0])
        return None

    async def delete_document(self, document_id: UUID) -> bool:
        """Delete document and its storage file"""
        # Get document to find storage path
        doc = await self.get_document(document_id)
        if not doc:
            return False
        
        # Delete from storage
        if doc.storage_path:
            try:
                self.supabase.storage.from_(self.bucket_name).remove([doc.storage_path])
            except Exception:
                pass  # Continue even if storage delete fails
        
        # Delete from database (cascades to chunks and embeddings)
        response = (
            self.supabase.table("documents")
            .delete()
            .eq("id", str(document_id))
            .execute()
        )
        return len(response.data) > 0

    async def download_document(self, document_id: UUID) -> Optional[bytes]:
        """Download document content from storage"""
        doc = await self.get_document(document_id)
        if not doc or not doc.storage_path:
            return None
        
        try:
            response = self.supabase.storage.from_(self.bucket_name).download(doc.storage_path)
            return response
        except Exception:
            return None

    async def get_chunks(self, document_id: UUID) -> List[DocumentChunk]:
        """Get all chunks for a document"""
        response = (
            self.supabase.table("document_chunks")
            .select("*")
            .eq("document_id", str(document_id))
            .order("chunk_index")
            .execute()
        )
        return [DocumentChunk(**chunk) for chunk in response.data]

    def _get_content_type(self, filename: str) -> str:
        """Get content type based on file extension"""
        ext = filename.split('.')[-1].lower()
        content_types = {
            'pdf': 'application/pdf',
            'doc': 'application/msword',
            'docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            'txt': 'text/plain',
        }
        return content_types.get(ext, 'application/octet-stream')
