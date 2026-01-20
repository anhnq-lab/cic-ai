from fastapi import APIRouter, Depends, HTTPException
from typing import List, Optional
from uuid import UUID
from supabase import Client

from app.core.supabase import get_supabase
from app.models.conversation import (
    Conversation,
    ConversationCreate,
    ConversationUpdate,
    Message,
    MessageCreate,
)
from app.services.conversation_service import ConversationService, MessageService

router = APIRouter(prefix="/conversations", tags=["conversations"])

@router.post("/", response_model=Conversation, status_code=201)
async def create_conversation(
    conversation: ConversationCreate,
    supabase: Client = Depends(get_supabase)
):
    """Create a new conversation"""
    service = ConversationService(supabase)
    return await service.create_conversation(conversation)

@router.get("/{conversation_id}", response_model=Conversation)
async def get_conversation(
    conversation_id: UUID,
    supabase: Client = Depends(get_supabase)
):
    """Get conversation by ID"""
    service = ConversationService(supabase)
    conversation = await service.get_conversation(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conversation

@router.get("/", response_model=List[Conversation])
async def list_conversations(
    user_id: Optional[UUID] = None,
    skip: int = 0,
    limit: int = 50,
    supabase: Client = Depends(get_supabase)
):
    """List conversations, optionally filtered by user"""
    service = ConversationService(supabase)
    return await service.list_conversations(user_id=user_id, skip=skip, limit=limit)

@router.patch("/{conversation_id}", response_model=Conversation)
async def update_conversation(
    conversation_id: UUID,
    conversation_update: ConversationUpdate,
    supabase: Client = Depends(get_supabase)
):
    """Update conversation metadata"""
    service = ConversationService(supabase)
    conversation = await service.update_conversation(conversation_id, conversation_update)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conversation

# Message endpoints
@router.post("/{conversation_id}/messages", response_model=Message, status_code=201)
async def create_message(
    conversation_id: UUID,
    message: MessageCreate,
    supabase: Client = Depends(get_supabase)
):
    """Create a new message in a conversation"""
    # Verify conversation exists
    conv_service = ConversationService(supabase)
    conversation = await conv_service.get_conversation(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    # Create message
    msg_service = MessageService(supabase)
    return await msg_service.create_message(message)

@router.get("/{conversation_id}/messages", response_model=List[Message])
async def get_messages(
    conversation_id: UUID,
    skip: int = 0,
    limit: int = 100,
    supabase: Client = Depends(get_supabase)
):
    """Get messages for a conversation"""
    service = MessageService(supabase)
    return await service.get_messages(conversation_id, skip=skip, limit=limit)
