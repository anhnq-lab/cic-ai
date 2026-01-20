from typing import List
from uuid import UUID
import google.generativeai as genai
from supabase import Client

from app.core.config import settings

# Configure Gemini API
genai.configure(api_key=settings.GEMINI_API_KEY)

class EmbeddingService:
    """Service for generating and storing embeddings using Gemini"""
    
    def __init__(self, supabase: Client):
        self.supabase = supabase
        self.model_name = "models/embedding-001"

    async def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for a single text using Gemini"""
        result = genai.embed_content(
            model=self.model_name,
            content=text,
            task_type="retrieval_document"
        )
        return result['embedding']

    async def generate_query_embedding(self, query: str) -> List[float]:
        """Generate embedding for a search query"""
        result = genai.embed_content(
            model=self.model_name,
            content=query,
            task_type="retrieval_query"
        )
        return result['embedding']

    async def embed_chunks(self, document_id: UUID) -> int:
        """
        Generate embeddings for all chunks of a document
        
        Returns:
            Number of embeddings created
        """
        # Get all chunks for document
        chunks_response = (
            self.supabase.table("document_chunks")
            .select("*")
            .eq("document_id", str(document_id))
            .execute()
        )
        
        if not chunks_response.data:
            return 0
        
        embedding_records = []
        
        # Generate embeddings for each chunk
        for chunk in chunks_response.data:
            try:
                embedding = await self.generate_embedding(chunk['content'])
                
                embedding_record = {
                    "chunk_id": chunk['id'],
                    "embedding": embedding,
                    "model_name": self.model_name
                }
                embedding_records.append(embedding_record)
            except Exception as e:
                print(f"Error generating embedding for chunk {chunk['id']}: {e}")
                continue
        
        # Batch insert embeddings
        if embedding_records:
            response = self.supabase.table("embeddings").insert(embedding_records).execute()
            return len(response.data)
        
        return 0

    async def get_embedding(self, chunk_id: UUID) -> List[float] | None:
        """Get embedding for a specific chunk"""
        response = (
            self.supabase.table("embeddings")
            .select("embedding")
            .eq("chunk_id", str(chunk_id))
            .execute()
        )
        
        if response.data:
            return response.data[0]['embedding']
        return None

    async def delete_embeddings(self, document_id: UUID) -> bool:
        """Delete all embeddings for a document's chunks"""
        # Get chunk IDs
        chunks_response = (
            self.supabase.table("document_chunks")
            .select("id")
            .eq("document_id", str(document_id))
            .execute()
        )
        
        chunk_ids = [chunk['id'] for chunk in chunks_response.data]
        
        if chunk_ids:
            # Delete embeddings for these chunks
            for chunk_id in chunk_ids:
                self.supabase.table("embeddings").delete().eq("chunk_id", chunk_id).execute()
            return True
        
        return False
