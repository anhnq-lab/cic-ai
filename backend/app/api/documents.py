from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks
from typing import List, Optional
from uuid import UUID
import io
from supabase import Client

from app.core.supabase import get_supabase
from app.models.document import Document, DocumentUpdate
from app.services.document_service import DocumentService
from app.services.chunking_service import ChunkingService
from app.services.embedding_service import EmbeddingService
from app.utils.text_extractor import TextExtractor

router = APIRouter(prefix="/documents", tags=["documents"])

async def process_document_background(
    document_id: UUID,
    file_bytes: bytes,
    file_type: str,
    supabase: Client
):
    """Background task to process document: extract text → chunk → embed"""
    try:
        # Update status to processing
        doc_service = DocumentService(supabase)
        await doc_service.update_document_status(document_id, "processing")
        
        # Extract text
        extractor = TextExtractor()
        extraction_result = extractor.extract_text(file_bytes, file_type)
        text = extraction_result['text']
        metadata = extraction_result['metadata']
        
        # Chunk document
        chunking_service = ChunkingService(supabase)
        await chunking_service.chunk_document(document_id, text, metadata)
        
        # Generate embeddings
        embedding_service = EmbeddingService(supabase)
        num_embeddings = await embedding_service.embed_chunks(document_id)
        
        # Update status to completed
        await doc_service.update_document_status(document_id, "completed")
        
    except Exception as e:
        # Update status to failed
        doc_service = DocumentService(supabase)
        await doc_service.update_document_status(
            document_id,
            "failed",
            error_message=str(e)
        )

@router.post("/upload", response_model=Document, status_code=201)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    knowledge_base_id: UUID = Form(...),
    supabase: Client = Depends(get_supabase)
):
    """
    Upload a document and process it in background
    
    Process: Upload → Extract → Chunk → Embed
    """
    # Validate file type
    allowed_types = ['pdf', 'docx', 'doc', 'txt']
    file_extension = file.filename.split('.')[-1].lower()
    if file_extension not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"File type .{file_extension} not supported. Allowed: {allowed_types}"
        )
    
    # Upload document
    service = DocumentService(supabase)
    file_bytes = await file.read()
    document = await service.upload_document(
        io.BytesIO(file_bytes),
        file.filename,
        knowledge_base_id
    )
    
    # Process in background
    background_tasks.add_task(
        process_document_background,
        document.id,
        file_bytes,
        file_extension,
        supabase
    )
    
    return document

@router.get("/", response_model=List[Document])
async def list_documents(
    knowledge_base_id: Optional[UUID] = None,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    supabase: Client = Depends(get_supabase)
):
    """List documents with optional filters"""
    service = DocumentService(supabase)
    return await service.list_documents(
        knowledge_base_id=knowledge_base_id,
        status=status,
        skip=skip,
        limit=limit
    )

@router.get("/{document_id}", response_model=Document)
async def get_document(
    document_id: UUID,
    supabase: Client = Depends(get_supabase)
):
    """Get document by ID"""
    service = DocumentService(supabase)
    document = await service.get_document(document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return document

@router.delete("/{document_id}", status_code=204)
async def delete_document(
    document_id: UUID,
    supabase: Client = Depends(get_supabase)
):
    """Delete document and all associated data"""
    service = DocumentService(supabase)
    success = await service.delete_document(document_id)
    if not success:
        raise HTTPException(status_code=404, detail="Document not found")

@router.get("/{document_id}/chunks")
async def get_document_chunks(
    document_id: UUID,
    supabase: Client = Depends(get_supabase)
):
    """Get all chunks for a document"""
    service = DocumentService(supabase)
    chunks = await service.get_chunks(document_id)
    return chunks
