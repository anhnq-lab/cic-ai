from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
from uuid import UUID

class KnowledgeBaseBase(BaseModel):
    name: str
    description: Optional[str] = None
    config: Dict[str, Any] = Field(default_factory=dict)

class KnowledgeBaseCreate(KnowledgeBaseBase):
    pass

class KnowledgeBaseUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    config: Optional[Dict[str, Any]] = None

class KnowledgeBase(KnowledgeBaseBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class DocumentBase(BaseModel):
    knowledge_base_id: UUID
    uploaded_by: Optional[UUID] = None
    title: str
    file_type: Optional[str] = None
    storage_path: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    status: str = "pending"

class DocumentCreate(DocumentBase):
    pass

class DocumentUpdate(BaseModel):
    title: Optional[str] = None
    status: Optional[str] = None
    error_message: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class Document(DocumentBase):
    id: UUID
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class DocumentChunkBase(BaseModel):
    document_id: UUID
    content: str
    chunk_index: int
    metadata: Dict[str, Any] = Field(default_factory=dict)

class DocumentChunk(DocumentChunkBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True

class EmbeddingBase(BaseModel):
    chunk_id: UUID
    embedding: list[float]
    model_name: str = "models/embedding-001"

class Embedding(EmbeddingBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True
