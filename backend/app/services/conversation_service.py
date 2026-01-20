from typing import List, Optional
from uuid import UUID
from supabase import Client
from app.models.conversation import (
    Conversation,
    ConversationCreate,
    ConversationUpdate,
    Message,
    MessageCreate,
)

class ConversationService:
    def __init__(self, supabase: Client):
        self.supabase = supabase

    async def create_conversation(self, conversation: ConversationCreate) -> Conversation:
        """Create a new conversation"""
        data = conversation.model_dump()
        data["user_id"] = str(data["user_id"])
        response = self.supabase.table("conversations").insert(data).execute()
        return Conversation(**response.data[0])

    async def get_conversation(self, conversation_id: UUID) -> Optional[Conversation]:
        """Get conversation by ID"""
        response = (
            self.supabase.table("conversations")
            .select("*")
            .eq("id", str(conversation_id))
            .execute()
        )
        if response.data:
            return Conversation(**response.data[0])
        return None

    async def list_conversations(
        self, user_id: Optional[UUID] = None, skip: int = 0, limit: int = 50
    ) -> List[Conversation]:
        """List conversations with optional user filter"""
        query = self.supabase.table("conversations").select("*")
        
        if user_id:
            query = query.eq("user_id", str(user_id))
        
        response = query.order("created_at", desc=True).range(skip, skip + limit - 1).execute()
        return [Conversation(**conv) for conv in response.data]

    async def update_conversation(
        self, conversation_id: UUID, conversation_update: ConversationUpdate
    ) -> Optional[Conversation]:
        """Update conversation metadata"""
        update_data = conversation_update.model_dump(exclude_unset=True)
        if not update_data:
            return await self.get_conversation(conversation_id)
        
        response = (
            self.supabase.table("conversations")
            .update(update_data)
            .eq("id", str(conversation_id))
            .execute()
        )
        if response.data:
            return Conversation(**response.data[0])
        return None


class MessageService:
    def __init__(self, supabase: Client):
        self.supabase = supabase

    async def create_message(self, message: MessageCreate) -> Message:
        """Create a new message"""
        data = message.model_dump()
        data["conversation_id"] = str(data["conversation_id"])
        response = self.supabase.table("messages").insert(data).execute()
        return Message(**response.data[0])

    async def get_messages(
        self, conversation_id: UUID, skip: int = 0, limit: int = 100
    ) -> List[Message]:
        """Get messages for a conversation"""
        response = (
            self.supabase.table("messages")
            .select("*")
            .eq("conversation_id", str(conversation_id))
            .order("created_at", desc=False)
            .range(skip, skip + limit - 1)
            .execute()
        )
        return [Message(**msg) for msg in response.data]

    async def get_message(self, message_id: UUID) -> Optional[Message]:
        """Get single message by ID"""
        response = (
            self.supabase.table("messages")
            .select("*")
            .eq("id", str(message_id))
            .execute()
        )
        if response.data:
            return Message(**response.data[0])
        return None
