from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID

class ConversationBase(BaseModel):
    user_id: UUID
    channel: str  # 'web', 'telegram'
    use_case: Optional[str] = None  # 'customer_support', 'hr', 'it_support', 'sales'
    metadata: Dict[str, Any] = Field(default_factory=dict)

class ConversationCreate(ConversationBase):
    pass

class ConversationUpdate(BaseModel):
    metadata: Optional[Dict[str, Any]] = None

class Conversation(ConversationBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class MessageBase(BaseModel):
    conversation_id: UUID
    role: str  # 'user', 'assistant', 'system'
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    response_time_ms: Optional[float] = None

class MessageCreate(MessageBase):
    pass

class Message(MessageBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True

class MessageSourceBase(BaseModel):
    message_id: UUID
    chunk_id: UUID
    relevance_score: float

class MessageSource(MessageSourceBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True
