from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID
from supabase import Client

from app.core.supabase import get_supabase
from app.services.chat_service import ChatService
from app.services.conversation_service import ConversationService
from app.models.conversation import ConversationCreate

router = APIRouter(prefix="/chat", tags=["chat"])

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="User message")
    conversation_id: Optional[UUID] = None
    use_rag: bool = Field(True, description="Enable RAG context retrieval")
    max_context_chunks: int = Field(5, ge=1, le=10, description="Max RAG context chunks")

class ChatResponse(BaseModel):
    conversation_id: UUID
    message_id: UUID
    response: str
    model_used: str
    response_time_ms: float
    sources: list
    rag_used: bool

@router.post("/", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    user_id: Optional[UUID] = None,  # TODO: Get from auth
    supabase: Client = Depends(get_supabase)
):
    """
    Send a message and get AI response
    
    Workflow:
    - Create conversation if needed
    - Retrieve RAG context (if enabled)
    - Generate LLM response with conversation history
    - Save messages
    - Return response with metadata
    """
    chat_service = ChatService(supabase)
    conversation_service = ConversationService(supabase)
    
    # Get or create conversation
    conversation_id = request.conversation_id
    
    if not conversation_id:
        # Create new conversation
        # For MVP, use hardcoded user_id or get from seed data
        if not user_id:
            # Get first user from database
            users_response = supabase.table("users").select("id").limit(1).execute()
            if users_response.data:
                user_id = UUID(users_response.data[0]['id'])
            else:
                raise HTTPException(
                    status_code=400,
                    detail="No user found. Please create a user first."
                )
        
        conversation = await conversation_service.create_conversation(
            ConversationCreate(
                user_id=user_id,
                channel="web",
                use_case="customer_support"
            )
        )
        conversation_id = conversation.id
    else:
        # Verify conversation exists
        conversation = await conversation_service.get_conversation(conversation_id)
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
    
    # Process chat
    result = await chat_service.chat(
        conversation_id=conversation_id,
        user_message=request.message,
        use_rag=request.use_rag,
        max_context_chunks=request.max_context_chunks
    )
    
    return ChatResponse(
        conversation_id=conversation_id,
        message_id=UUID(result['message_id']),
        response=result['response'],
        model_used=result['model_used'],
        response_time_ms=result['response_time_ms'],
        sources=result['sources'],
        rag_used=result['rag_used']
    )

@router.get("/conversations/{conversation_id}/messages")
async def get_conversation_messages(
    conversation_id: UUID,
    skip: int = 0,
    limit: int = 50,
    supabase: Client = Depends(get_supabase)
):
    """Get all messages in a conversation"""
    from app.services.conversation_service import MessageService
    
    service = MessageService(supabase)
    messages = await service.get_messages(
        conversation_id,
        skip=skip,
        limit=limit
    )
    return messages
