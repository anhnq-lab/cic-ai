from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from typing import List, Dict, Any
from supabase import Client

from app.core.supabase import get_supabase
from app.services.rag_service import RAGService

router = APIRouter(prefix="/search", tags=["search"])

class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1, description="Search query")
    match_count: int = Field(10, ge=1, le=50, description="Number of results")
    alpha: float = Field(0.5, ge=0.0, le=1.0, description="Hybrid search weight (0=semantic, 1=keyword)")

class SearchResponse(BaseModel):
    results: List[Dict[str, Any]]
    query: str
    total_results: int

@router.post("/hybrid", response_model=SearchResponse)
async def hybrid_search(
    request: SearchRequest,
    supabase: Client = Depends(get_supabase)
):
    """
    Hybrid search combining semantic and keyword search
    
    - alpha=0.0: Pure semantic (vector similarity)
    - alpha=0.5: Balanced hybrid (default)
    - alpha=1.0: Pure keyword (BM25)
    """
    service = RAGService(supabase)
    results = await service.hybrid_search(
        query=request.query,
        match_count=request.match_count,
        alpha=request.alpha
    )
    
    return SearchResponse(
        results=results,
        query=request.query,
        total_results=len(results)
    )

@router.post("/semantic", response_model=SearchResponse)
async def semantic_search(
    request: SearchRequest,
    supabase: Client = Depends(get_supabase)
):
    """Pure semantic (vector similarity) search"""
    service = RAGService(supabase)
    results = await service.semantic_search(
        query=request.query,
        match_count=request.match_count
    )
    
    return SearchResponse(
        results=results,
        query=request.query,
        total_results=len(results)
    )

@router.post("/keyword", response_model=SearchResponse)
async def keyword_search(
    request: SearchRequest,
    supabase: Client = Depends(get_supabase)
):
    """Pure keyword (BM25) search"""
    service = RAGService(supabase)
    results = await service.keyword_search(
        query=request.query,
        match_count=request.match_count
    )
    
    return SearchResponse(
        results=results,
        query=request.query,
        total_results=len(results)
    )

@router.post("/context")
async def get_context(
    request: SearchRequest,
    supabase: Client = Depends(get_supabase)
):
    """Get assembled context for LLM prompting"""
    service = RAGService(supabase)
    context = await service.get_context_for_llm(
        query=request.query,
        max_chunks=request.match_count
    )
    return context
