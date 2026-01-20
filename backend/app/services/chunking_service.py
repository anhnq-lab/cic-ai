from typing import List, Dict, Any
from uuid import UUID
from supabase import Client

class ChunkingService:
    """Service for chunking documents into smaller pieces"""
    
    def __init__(self, supabase: Client):
        self.supabase = supabase
        self.chunk_size = 1000  # characters
        self.chunk_overlap = 200  # characters

    async def chunk_document(
        self,
        document_id: UUID,
        text: str,
        metadata: Dict[str, Any] = None
    ) -> List[Dict[str, Any]]:
        """
        Chunk document text with overlap
        
        Args:
            document_id: Document UUID
            text: Full document text
            metadata: Optional metadata from extraction
            
        Returns:
            List of created chunks
        """
        chunks = self._split_text(text)
        chunk_records = []
        
        for idx, chunk_text in enumerate(chunks):
            chunk_data = {
                "document_id": str(document_id),
                "content": chunk_text,
                "chunk_index": idx,
                "metadata": {
                    "char_count": len(chunk_text),
                    "word_count": len(chunk_text.split()),
                    **(metadata or {})
                }
            }
            chunk_records.append(chunk_data)
        
        # Batch insert chunks
        if chunk_records:
            response = self.supabase.table("document_chunks").insert(chunk_records).execute()
            return response.data
        
        return []

    def _split_text(self, text: str) -> List[str]:
        """
        Split text into chunks with overlap
        
        Simple character-based splitting with overlap.
        Future enhancement: Use semantic splitting (LangChain TextSplitter)
        """
        chunks = []
        start = 0
        text_length = len(text)
        
        while start < text_length:
            end = start + self.chunk_size
            
            # If not at the end, try to break at sentence boundary
            if end < text_length:
                # Look for sentence endings in the last 100 chars
                chunk_text = text[start:end]
                last_period = chunk_text.rfind('.')
                last_newline = chunk_text.rfind('\n')
                last_question = chunk_text.rfind('?')
                last_exclamation = chunk_text.rfind('!')
                
                # Find the last sentence boundary
                boundaries = [b for b in [last_period, last_newline, last_question, last_exclamation] if b > self.chunk_size - 100]
                
                if boundaries:
                    end = start + max(boundaries) + 1
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            # Move start forward with overlap
            start = end - self.chunk_overlap if end < text_length else end
        
        return chunks

    async def get_chunks(self, document_id: UUID) -> List[Dict[str, Any]]:
        """Get all chunks for a document"""
        response = (
            self.supabase.table("document_chunks")
            .select("*")
            .eq("document_id", str(document_id))
            .order("chunk_index")
            .execute()
        )
        return response.data

    async def delete_chunks(self, document_id: UUID) -> bool:
        """Delete all chunks for a document"""
        response = (
            self.supabase.table("document_chunks")
            .delete()
            .eq("document_id", str(document_id))
            .execute()
        )
        return len(response.data) > 0
