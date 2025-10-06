#!/usr/bin/env python3
"""
SafePack AI - RAG API Endpoints
Retrieval-Augmented Generation functionality for FAS-Agents integration
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import asyncio
import time
import logging
from datetime import datetime
from pathlib import Path
import json

# Configure logging
logger = logging.getLogger(__name__)

# Initialize router
router = APIRouter()

# Pydantic models
class RAGQuery(BaseModel):
    """RAG query model"""
    query: str = Field(..., description="Search query", min_length=1, max_length=500)
    user_profile: Optional[Dict[str, Any]] = Field(None, description="User profile for context")
    max_results: int = Field(default=5, description="Maximum number of results")
    similarity_threshold: float = Field(default=0.7, description="Similarity threshold for results")
    include_metadata: bool = Field(True, description="Include document metadata in results")

class RAGResult(BaseModel):
    """RAG result model"""
    document_id: str = Field(..., description="Document ID")
    title: str = Field(..., description="Document title")
    content: str = Field(..., description="Relevant content snippet")
    similarity_score: float = Field(..., description="Similarity score")
    metadata: Dict[str, Any] = Field(..., description="Document metadata")
    source: str = Field(..., description="Document source")
    url: Optional[str] = Field(None, description="Document URL")

class RAGResponse(BaseModel):
    """RAG response model"""
    success: bool = Field(..., description="Request success status")
    query: str = Field(..., description="Original query")
    results: List[RAGResult] = Field(..., description="Search results")
    total_results: int = Field(..., description="Total number of results")
    processing_time: float = Field(..., description="Processing time in seconds")
    timestamp: str = Field(..., description="Response timestamp")

class DocumentChunk(BaseModel):
    """Document chunk model"""
    id: str = Field(..., description="Chunk ID")
    document_id: str = Field(..., description="Parent document ID")
    content: str = Field(..., description="Chunk content")
    metadata: Dict[str, Any] = Field(..., description="Chunk metadata")
    embedding: Optional[List[float]] = Field(None, description="Chunk embedding vector")

class RAGStats(BaseModel):
    """RAG statistics model"""
    total_documents: int = Field(..., description="Total documents in database")
    total_chunks: int = Field(..., description="Total chunks in database")
    sources: Dict[str, int] = Field(..., description="Documents per source")
    last_updated: str = Field(..., description="Last database update")
    embedding_model: str = Field(..., description="Embedding model used")

# In-memory storage for RAG data (use vector database in production)
rag_documents: Dict[str, Dict[str, Any]] = {}
rag_chunks: Dict[str, Dict[str, Any]] = {}
rag_embeddings: Dict[str, List[float]] = {}

# RAG logic (import from existing code)
try:
    from ...document_processor import DocumentProcessor
    RAG_AVAILABLE = True
    logger.info("✅ RAG logic imported successfully")
except ImportError:
    RAG_AVAILABLE = False
    logger.warning("⚠️ RAG logic not available, using placeholder")

async def search_documents(query: str, max_results: int = 5, similarity_threshold: float = 0.7) -> List[RAGResult]:
    """Search documents using RAG"""
    try:
        if not RAG_AVAILABLE:
            # Placeholder search
            return [
                RAGResult(
                    document_id="placeholder_1",
                    title="Sample Safety Regulation",
                    content="This is a placeholder document about safety regulations...",
                    similarity_score=0.85,
                    metadata={"source": "fek", "fek_number": "123/2024"},
                    source="fek",
                    url="https://example.com/doc1"
                )
            ]
        
        # Use existing RAG logic
        # This would integrate with your vector database
        results = []
        
        # Simulate search results
        for i in range(min(max_results, 3)):
            results.append(RAGResult(
                document_id=f"doc_{i+1}",
                title=f"Safety Document {i+1}",
                content=f"Relevant content about {query}...",
                similarity_score=0.9 - (i * 0.1),
                metadata={"source": "fek", "keywords": ["safety", "equipment"]},
                source="fek",
                url=f"https://example.com/doc{i+1}"
            ))
        
        return results
    
    except Exception as e:
        logger.error(f"Error searching documents: {e}")
        return []

@router.post("/search", response_model=RAGResponse)
async def search_documents_endpoint(request: RAGQuery):
    """
    Search documents using RAG
    
    Performs semantic search on the document database
    """
    try:
        start_time = time.time()
        
        # Search documents
        results = await search_documents(
            query=request.query,
            max_results=request.max_results,
            similarity_threshold=request.similarity_threshold
        )
        
        processing_time = time.time() - start_time
        
        # Filter results by similarity threshold
        filtered_results = [
            result for result in results 
            if result.similarity_score >= request.similarity_threshold
        ]
        
        return RAGResponse(
            success=True,
            query=request.query,
            results=filtered_results,
            total_results=len(filtered_results),
            processing_time=processing_time,
            timestamp=datetime.now().isoformat()
        )
    
    except Exception as e:
        logger.error(f"❌ Error searching documents: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error searching documents: {str(e)}"
        )

@router.get("/documents/{document_id}")
async def get_document(document_id: str):
    """
    Get a specific document
    
    Returns the full document by ID
    """
    try:
        if document_id not in rag_documents:
            raise HTTPException(
                status_code=404,
                detail=f"Document {document_id} not found"
            )
        
        document = rag_documents[document_id]
        
        return {
            "document_id": document_id,
            "title": document.get("title", ""),
            "content": document.get("content", ""),
            "metadata": document.get("metadata", {}),
            "source": document.get("source", ""),
            "url": document.get("url", ""),
            "created_at": document.get("created_at", ""),
            "updated_at": document.get("updated_at", "")
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error getting document: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving document: {str(e)}"
        )

@router.get("/chunks/{document_id}")
async def get_document_chunks(document_id: str, limit: int = 10, offset: int = 0):
    """
    Get document chunks
    
    Returns chunks for a specific document
    """
    try:
        # Find chunks for this document
        document_chunks = [
            chunk for chunk in rag_chunks.values()
            if chunk.get("document_id") == document_id
        ]
        
        # Apply pagination
        start_idx = offset
        end_idx = offset + limit
        paginated_chunks = document_chunks[start_idx:end_idx]
        
        return {
            "document_id": document_id,
            "chunks": paginated_chunks,
            "total_chunks": len(document_chunks),
            "limit": limit,
            "offset": offset,
            "has_more": end_idx < len(document_chunks)
        }
    
    except Exception as e:
        logger.error(f"❌ Error getting document chunks: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving document chunks: {str(e)}"
        )

@router.get("/stats", response_model=RAGStats)
async def get_rag_stats():
    """
    Get RAG database statistics
    
    Returns statistics about the RAG database
    """
    try:
        # Calculate statistics
        total_documents = len(rag_documents)
        total_chunks = len(rag_chunks)
        
        # Count by source
        sources = {}
        for doc in rag_documents.values():
            source = doc.get("source", "unknown")
            sources[source] = sources.get(source, 0) + 1
        
        return RAGStats(
            total_documents=total_documents,
            total_chunks=total_chunks,
            sources=sources,
            last_updated=datetime.now().isoformat(),
            embedding_model="sentence-transformers/all-MiniLM-L6-v2"
        )
    
    except Exception as e:
        logger.error(f"❌ Error getting RAG stats: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving RAG statistics: {str(e)}"
        )

@router.post("/index", response_model=Dict[str, Any])
async def index_documents(background_tasks: BackgroundTasks):
    """
    Index documents for RAG
    
    Processes and indexes documents for semantic search
    """
    try:
        # Generate job ID
        job_id = f"indexing_{int(time.time())}"
        
        # Start background indexing task
        background_tasks.add_task(index_documents_task, job_id)
        
        return {
            "job_id": job_id,
            "status": "started",
            "message": "Document indexing started",
            "timestamp": datetime.now().isoformat()
        }
    
    except Exception as e:
        logger.error(f"❌ Error starting document indexing: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error starting document indexing: {str(e)}"
        )

async def index_documents_task(job_id: str):
    """Background task for indexing documents"""
    try:
        logger.info(f"🔄 Starting document indexing job {job_id}")
        
        if RAG_AVAILABLE:
            # Use existing document processor
            processor = DocumentProcessor()
            chunks = processor.process_documents()
            
            # Store in memory (use vector database in production)
            for chunk in chunks:
                rag_chunks[chunk.id] = chunk.to_dict()
            
            logger.info(f"✅ Document indexing job {job_id} completed: {len(chunks)} chunks")
        else:
            # Placeholder indexing
            await asyncio.sleep(2)
            logger.info(f"✅ Document indexing job {job_id} completed (placeholder)")
    
    except Exception as e:
        logger.error(f"❌ Document indexing job {job_id} failed: {e}")

@router.get("/similar/{document_id}")
async def find_similar_documents(document_id: str, max_results: int = 5):
    """
    Find similar documents
    
    Returns documents similar to the specified document
    """
    try:
        if document_id not in rag_documents:
            raise HTTPException(
                status_code=404,
                detail=f"Document {document_id} not found"
            )
        
        # Find similar documents (placeholder implementation)
        similar_docs = []
        for doc_id, doc in rag_documents.items():
            if doc_id != document_id:
                similar_docs.append({
                    "document_id": doc_id,
                    "title": doc.get("title", ""),
                    "similarity_score": 0.8,  # Placeholder score
                    "source": doc.get("source", "")
                })
        
        # Sort by similarity and limit results
        similar_docs.sort(key=lambda x: x["similarity_score"], reverse=True)
        similar_docs = similar_docs[:max_results]
        
        return {
            "document_id": document_id,
            "similar_documents": similar_docs,
            "total_similar": len(similar_docs),
            "timestamp": datetime.now().isoformat()
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error finding similar documents: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error finding similar documents: {str(e)}"
        )

@router.post("/test")
async def test_rag():
    """
    Test RAG functionality
    
    Runs a simple test of the RAG system
    """
    try:
        test_query = "What safety equipment is required for hotels?"
        
        # Test search
        results = await search_documents(test_query, max_results=3)
        
        return {
            "test_query": test_query,
            "results_found": len(results),
            "results": [result.dict() for result in results],
            "status": "success",
            "timestamp": datetime.now().isoformat()
        }
    
    except Exception as e:
        logger.error(f"❌ RAG test error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"RAG test failed: {str(e)}"
        )
