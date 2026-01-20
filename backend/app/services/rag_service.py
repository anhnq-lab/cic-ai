from typing import List, Dict, Any
from uuid import UUID
from supabase import Client

from app.services.embedding_service import EmbeddingService

class RAGService:
    """Service for RAG (Retrieval-Augmented Generation) operations"""
    
    def __init__(self, supabase: Client):
        self.supabase = supabase
        self.embedding_service = EmbeddingService(supabase)

    async def hybrid_search(
        self,
        query: str,
        match_count: int = 10,
        alpha: float = 0.5
    ) -> List[Dict[str, Any]]:
        """
        Perform hybrid search combining semantic and keyword search
        
        Args:
            query: Search query
            match_count: Number of results to return
            alpha: Weight between semantic (0) and keyword (1) search
            
        Returns:
            List of search results with content, score, and metadata
        """
        # Generate query embedding
        query_embedding = await self.embedding_service.generate_query_embedding(query)
        
        # Call Supabase function for hybrid search
        response = self.supabase.rpc(
            'hybrid_search',
            {
                'query_text': query,
                'query_embedding': query_embedding,
                'match_count': match_count,
                'alpha': alpha
            }
        ).execute()
        
        return response.data

    async def semantic_search(
        self,
        query: str,
        match_count: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Perform pure semantic (vector similarity) search
        
        Args:
            query: Search query
            match_count: Number of results to return
            
        Returns:
            List of search results with content and similarity score
        """
        # Generate query embedding
        query_embedding = await self.embedding_service.generate_query_embedding(query)
        
        # Vector similarity search
        response = (
            self.supabase.table("embeddings")
            .select("chunk_id, embedding")
            .execute()
        )
        
        # Calculate cosine similarity and sort
        # Note: In production, this should use pgvector distance operator in SQL
        # For now, using hybrid_search with alpha=0 for pure semantic
        return await self.hybrid_search(query, match_count, alpha=0.0)

    async def keyword_search(
        self,
        query: str,
        match_count: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Perform pure keyword (BM25) search
        
        Args:
            query: Search query
            match_count: Number of results to return
            
        Returns:
            List of search results with content and relevance score
        """
        # Use hybrid_search with alpha=1 for pure keyword search
        return await self.hybrid_search(query, match_count, alpha=1.0)

    async def get_context_for_llm(
        self,
        query: str,
        max_chunks: int = 5
    ) -> Dict[str, Any]:
        """
        Get relevant context for LLM to answer query
        
        Args:
            query: User query
            max_chunks: Maximum number of context chunks
            
        Returns:
            Dict with context text and source metadata
        """
        # Get relevant chunks via hybrid search
        results = await self.hybrid_search(query, match_count=max_chunks)
        
        if not results:
            return {
                "context": "",
                "sources": [],
                "found_relevant": False
            }
        
        # Assemble context
        context_parts = []
        sources = []
        
        for idx, result in enumerate(results, start=1):
            context_parts.append(f"[Source {idx}]\n{result['content']}\n")
            sources.append({
                "chunk_id": result['chunk_id'],
                "document_title": result['document_title'],
                "score": result['combined_score']
            })
        
        return {
            "context": "\n".join(context_parts),
            "sources": sources,
            "found_relevant": True
        }
