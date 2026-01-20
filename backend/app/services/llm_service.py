from typing import List, Dict, Any, Optional, AsyncGenerator
import google.generativeai as genai
from app.core.config import settings

# Configure Gemini
genai.configure(api_key=settings.GEMINI_API_KEY)

class LLMService:
    """Service for LLM operations using Google Gemini"""
    
    def __init__(self):
        # Model configurations
        self.flash_model = genai.GenerativeModel('gemini-2.0-flash-exp')
        self.pro_model = genai.GenerativeModel('gemini-1.5-pro')
        
        # Generation config
        self.generation_config = {
            'temperature': 0.7,
            'top_p': 0.95,
            'top_k': 40,
            'max_output_tokens': 2048,
        }
        
        # Safety settings
        self.safety_settings = [
            {
                "category": "HARM_CATEGORY_HARASSMENT",
                "threshold": "BLOCK_MEDIUM_AND_ABOVE"
            },
            {
                "category": "HARM_CATEGORY_HATE_SPEECH",
                "threshold": "BLOCK_MEDIUM_AND_ABOVE"
            },
            {
                "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                "threshold": "BLOCK_MEDIUM_AND_ABOVE"
            },
            {
                "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                "threshold": "BLOCK_MEDIUM_AND_ABOVE"
            },
        ]

    async def generate_response(
        self,
        prompt: str,
        use_pro: bool = False,
        system_instruction: Optional[str] = None
    ) -> str:
        """
        Generate response using Gemini
        
        Args:
            prompt: User prompt
            use_pro: Use Gemini Pro instead of Flash (for complex queries)
            system_instruction: Optional system instruction
            
        Returns:
            Generated text response
        """
        model = self.pro_model if use_pro else self.flash_model
        
        if system_instruction:
            model = genai.GenerativeModel(
                model_name=model.model_name,
                system_instruction=system_instruction
            )
        
        response = model.generate_content(
            prompt,
            generation_config=self.generation_config,
            safety_settings=self.safety_settings
        )
        
        return response.text

    async def generate_response_stream(
        self,
        prompt: str,
        use_pro: bool = False,
        system_instruction: Optional[str] = None
    ) -> AsyncGenerator[str, None]:
        """
        Generate streaming response using Gemini
        
        Args:
            prompt: User prompt
            use_pro: Use Gemini Pro instead of Flash
            system_instruction: Optional system instruction
            
        Yields:
            Response chunks as they're generated
        """
        model = self.pro_model if use_pro else self.flash_model
        
        if system_instruction:
            model = genai.GenerativeModel(
                model_name=model.model_name,
                system_instruction=system_instruction
            )
        
        response = model.generate_content(
            prompt,
            generation_config=self.generation_config,
            safety_settings=self.safety_settings,
            stream=True
        )
        
        for chunk in response:
            if chunk.text:
                yield chunk.text

    def should_use_pro(self, query: str, context_length: int = 0) -> bool:
        """
        Determine if we should use Pro model based on query complexity
        
        Criteria for Pro:
        - Very long queries (>500 chars)
        - Large context (>5000 chars)
        - Complex questions (multiple sub-questions, analysis, comparison)
        
        Returns:
            True if should use Pro, False for Flash
        """
        # Long query
        if len(query) > 500:
            return True
        
        # Large context
        if context_length > 5000:
            return True
        
        # Keywords indicating complex analysis
        complex_keywords = [
            'compare', 'analyze', 'explain in detail', 'comprehensive',
            'breakdown', 'step by step', 'elaborate', 'summarize all',
            'what are all', 'list all'
        ]
        
        query_lower = query.lower()
        if any(keyword in query_lower for keyword in complex_keywords):
            return True
        
        return False

    async def generate_with_rag(
        self,
        query: str,
        context: str,
        sources: List[Dict[str, Any]],
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Generate response using RAG context
        
        Args:
            query: User query
            context: Retrieved context from RAG
            sources: Source documents with metadata
            conversation_history: Previous messages for context
            
        Returns:
            Dict with response text and metadata
        """
        # Decide model
        use_pro = self.should_use_pro(query, len(context))
        
        # Build system instruction
        system_instruction = """You are an enterprise AI assistant with access to company knowledge base.

Your responsibilities:
1. Answer questions accurately based on the provided context
2. If the context doesn't contain the answer, say so clearly
3. Cite sources when possible
4. Be concise but comprehensive
5. Maintain professional tone

If you don't know the answer or the context doesn't provide enough information, say:
"I don't have enough information in the knowledge base to answer this question accurately."
"""
        
        # Build prompt with context
        prompt_parts = []
        
        # Add conversation history if exists
        if conversation_history:
            prompt_parts.append("=== Previous Conversation ===")
            for msg in conversation_history[-5:]:  # Last 5 messages
                role = msg.get('role', 'user')
                content = msg.get('content', '')
                prompt_parts.append(f"{role.upper()}: {content}")
            prompt_parts.append("")
        
        # Add context
        prompt_parts.append("=== Knowledge Base Context ===")
        prompt_parts.append(context)
        prompt_parts.append("")
        
        # Add sources
        prompt_parts.append("=== Sources ===")
        for idx, source in enumerate(sources, start=1):
            prompt_parts.append(f"[{idx}] {source.get('document_title', 'Unknown')}")
        prompt_parts.append("")
        
        # Add user query
        prompt_parts.append("=== User Question ===")
        prompt_parts.append(query)
        prompt_parts.append("")
        prompt_parts.append("Please answer based on the context above. If citing sources, use [1], [2], etc.")
        
        prompt = "\n".join(prompt_parts)
        
        # Generate response
        response_text = await self.generate_response(
            prompt,
            use_pro=use_pro,
            system_instruction=system_instruction
        )
        
        return {
            "response": response_text,
            "model_used": "gemini-1.5-pro" if use_pro else "gemini-2.0-flash-exp",
            "sources": sources,
            "has_context": bool(context.strip())
        }
