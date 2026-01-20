from typing import List, Dict, Any, Optional
from uuid import UUID
import time
from supabase import Client

from app.services.rag_service import RAGService
from app.services.llm_service import LLMService
from app.services.conversation_service import ConversationService, MessageService
from app.models.conversation import MessageCreate

class ChatService:
    """Orchestration service for chat: RAG + LLM + Conversation Management"""
    
    def __init__(self, supabase: Client):
        self.supabase = supabase
        self.rag_service = RAGService(supabase)
        self.llm_service = LLMService()
        self.conversation_service = ConversationService(supabase)
        self.message_service = MessageService(supabase)

    async def chat(
        self,
        conversation_id: UUID,
        user_message: str,
        use_rag: bool = True,
        max_context_chunks: int = 5
    ) -> Dict[str, Any]:
        """
        Process user message and generate response
        
        Workflow:
        1. Save user message
        2. Get RAG context (if enabled)
        3. Get conversation history
        4. Generate LLM response
        5. Save assistant message
        6. Return response with metadata
        
        Args:
            conversation_id: Conversation UUID
            user_message: User's message
            use_rag: Whether to use RAG for context
            max_context_chunks: Max chunks to retrieve
            
        Returns:
            Dict with response and metadata
        """
        start_time = time.time()
        
        # 1. Save user message
        user_msg = await self.message_service.create_message(
            MessageCreate(
                conversation_id=conversation_id,
                role="user",
                content=user_message
            )
        )
        
        # 2. Get RAG context if enabled
        rag_context = None
        sources = []
        
        if use_rag:
            rag_result = await self.rag_service.get_context_for_llm(
                user_message,
                max_chunks=max_context_chunks
            )
            rag_context = rag_result.get('context', '')
            sources = rag_result.get('sources', [])
        
        # 3. Get conversation history (last 10 messages)
        history_messages = await self.message_service.get_messages(
            conversation_id,
            skip=0,
            limit=10
        )
        
        # Convert to format LLM expects
        conversation_history = [
            {
                "role": msg.role,
                "content": msg.content
            }
            for msg in history_messages[:-1]  # Exclude the message we just added
        ]
        
        # 4. Generate LLM response
        if use_rag and rag_context:
            # Use RAG-aware generation
            llm_result = await self.llm_service.generate_with_rag(
                query=user_message,
                context=rag_context,
                sources=sources,
                conversation_history=conversation_history
            )
            response_text = llm_result['response']
            model_used = llm_result['model_used']
        else:
            # Direct LLM generation without RAG
            # Build prompt with conversation history
            if conversation_history:
                history_text = "\n".join([
                    f"{msg['role'].upper()}: {msg['content']}"
                    for msg in conversation_history[-5:]
                ])
                prompt = f"{history_text}\n\nUSER: {user_message}\n\nASSISTANT:"
            else:
                prompt = user_message
            
            response_text = await self.llm_service.generate_response(prompt)
            model_used = "gemini-2.0-flash-exp"
        
        # 5. Save assistant message
        response_time_ms = (time.time() - start_time) * 1000
        
        assistant_msg = await self.message_service.create_message(
            MessageCreate(
                conversation_id=conversation_id,
                role="assistant",
                content=response_text,
                metadata={
                    "model": model_used,
                    "sources": sources if use_rag else [],
                    "rag_enabled": use_rag
                },
                response_time_ms=response_time_ms
            )
        )
        
        # 6. Return result
        return {
            "message_id": str(assistant_msg.id),
            "response": response_text,
            "model_used": model_used,
            "response_time_ms": response_time_ms,
            "sources": sources if use_rag else [],
            "rag_used": use_rag and bool(rag_context)
        }

    async def chat_stream(
        self,
        conversation_id: UUID,
        user_message: str,
        use_rag: bool = True,
        max_context_chunks: int = 5
    ):
        """
        Process user message and stream response
        
        Note: Streaming implementation
        For MVP, using non-streaming chat()
        Future: Implement proper streaming with SSE
        """
        # For now, call regular chat
        # TODO: Implement proper streaming
        result = await self.chat(
            conversation_id,
            user_message,
            use_rag,
            max_context_chunks
        )
        yield result['response']
