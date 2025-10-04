"""
Vector store implementation using ChromaDB
"""

import os
import json
from typing import List, Dict, Any, Optional, Tuple
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import numpy as np
from .models import DocumentChunk, SearchResult, SearchQuery, Document


class VectorStore:
    """Vector store for document embeddings using ChromaDB"""
    
    def __init__(self, persist_directory: str = "./data/vector_db", 
                 embedding_model: str = "all-MiniLM-L6-v2"):
        self.persist_directory = persist_directory
        self.embedding_model_name = embedding_model
        
        # Initialize embedding model
        self.embedding_model = SentenceTransformer(embedding_model)
        
        # Initialize ChromaDB
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="safepack_documents",
            metadata={"description": "SafePack AI legal documents and safety standards"}
        )
    
    def add_chunks(self, chunks: List[DocumentChunk]) -> bool:
        """
        Add document chunks to the vector store
        
        Args:
            chunks: List of document chunks to add
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Prepare data for ChromaDB
            ids = [chunk.id for chunk in chunks]
            documents = [chunk.content for chunk in chunks]
            metadatas = [chunk.metadata for chunk in chunks]
            
            # Generate embeddings
            embeddings = self.embedding_model.encode(documents).tolist()
            
            # Add to collection
            self.collection.add(
                ids=ids,
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas
            )
            
            return True
            
        except Exception as e:
            print(f"Error adding chunks to vector store: {e}")
            return False
    
    def search(self, query: SearchQuery) -> List[SearchResult]:
        """
        Search for relevant documents
        
        Args:
            query: Search query with filters
            
        Returns:
            List of search results
        """
        try:
            # Generate query embedding
            query_embedding = self.embedding_model.encode([query.query_text]).tolist()[0]
            
            # Prepare where clause for filtering
            where_clause = {}
            if query.document_types:
                where_clause["document_type"] = {"$in": [dt.value for dt in query.document_types]}
            if query.sources:
                where_clause["source"] = {"$in": [s.value for s in query.sources]}
            
            # Search in ChromaDB
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=query.max_results,
                where=where_clause if where_clause else None
            )
            
            # Convert to SearchResult objects
            search_results = []
            if results['ids'] and results['ids'][0]:
                for i, doc_id in enumerate(results['ids'][0]):
                    score = 1 - results['distances'][0][i]  # Convert distance to similarity
                    
                    if score >= query.min_score:
                        # Reconstruct document chunk
                        chunk = self._reconstruct_chunk(
                            doc_id, 
                            results['documents'][0][i],
                            results['metadatas'][0][i]
                        )
                        
                        # Create document object
                        document = self._create_document_from_chunk(chunk)
                        
                        # Create search result
                        search_result = SearchResult(
                            document=document,
                            score=score,
                            relevance_explanation=self._generate_relevance_explanation(
                                query, chunk, score
                            ),
                            matched_sections=[chunk.content],
                            legal_citations=self._extract_legal_citations(chunk)
                        )
                        
                        search_results.append(search_result)
            
            return search_results
            
        except Exception as e:
            print(f"Error searching vector store: {e}")
            return []
    
    def search_by_user_profile(self, user_profile: Dict[str, Any], 
                              risk_profile: Dict[str, Any], 
                              max_results: int = 10) -> List[SearchResult]:
        """
        Search for documents relevant to user profile and risk assessment
        
        Args:
            user_profile: User profile information
            risk_profile: Risk assessment information
            max_results: Maximum number of results
            
        Returns:
            List of relevant search results
        """
        # Build search query based on user profile
        query_parts = []
        
        # Add user type and business sector
        if user_profile.get('user_type'):
            query_parts.append(f"{user_profile['user_type']} safety requirements")
        
        if user_profile.get('business_sector'):
            query_parts.append(f"{user_profile['business_sector']} regulations")
        
        # Add facility-specific requirements
        facilities = user_profile.get('facilities', [])
        for facility in facilities:
            query_parts.append(f"{facility} safety equipment")
        
        # Add risk-specific requirements
        primary_risks = risk_profile.get('primary_risks', [])
        for risk in primary_risks:
            query_parts.append(f"{risk} prevention equipment")
        
        # Combine query parts
        query_text = " ".join(query_parts)
        
        # Create search query
        search_query = SearchQuery(
            query_text=query_text,
            user_profile=user_profile,
            risk_profile=risk_profile,
            max_results=max_results,
            min_score=0.6
        )
        
        return self.search(search_query)
    
    def get_document_by_id(self, document_id: str) -> Optional[Document]:
        """Get document by ID"""
        try:
            results = self.collection.get(ids=[document_id])
            if results['ids']:
                chunk = self._reconstruct_chunk(
                    document_id,
                    results['documents'][0],
                    results['metadatas'][0]
                )
                return self._create_document_from_chunk(chunk)
            return None
        except Exception as e:
            print(f"Error getting document by ID: {e}")
            return None
    
    def delete_document(self, document_id: str) -> bool:
        """Delete document from vector store"""
        try:
            # Get all chunks for this document
            results = self.collection.get(
                where={"document_id": document_id}
            )
            
            if results['ids']:
                self.collection.delete(ids=results['ids'])
                return True
            return False
            
        except Exception as e:
            print(f"Error deleting document: {e}")
            return False
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the collection"""
        try:
            count = self.collection.count()
            return {
                "total_documents": count,
                "embedding_model": self.embedding_model_name,
                "persist_directory": self.persist_directory
            }
        except Exception as e:
            print(f"Error getting collection stats: {e}")
            return {}
    
    def _reconstruct_chunk(self, chunk_id: str, content: str, metadata: Dict[str, Any]) -> DocumentChunk:
        """Reconstruct DocumentChunk from ChromaDB data"""
        return DocumentChunk(
            id=chunk_id,
            document_id=metadata.get('document_id', ''),
            chunk_index=metadata.get('chunk_index', 0),
            content=content,
            metadata=metadata
        )
    
    def _create_document_from_chunk(self, chunk: DocumentChunk) -> Document:
        """Create Document object from chunk"""
        from .models import DocumentType, DocumentSource
        
        return Document(
            id=chunk.document_id,
            title=chunk.metadata.get('document_title', 'Unknown'),
            content=chunk.content,
            document_type=DocumentType(chunk.metadata.get('document_type', 'legal_regulation')),
            source=DocumentSource(chunk.metadata.get('source', 'manual')),
            metadata=chunk.metadata
        )
    
    def _generate_relevance_explanation(self, query: SearchQuery, chunk: DocumentChunk, score: float) -> str:
        """Generate explanation for why this result is relevant"""
        explanations = []
        
        # Check for keyword matches
        query_lower = query.query_text.lower()
        content_lower = chunk.content.lower()
        
        # Extract key terms from query
        query_terms = set(query_lower.split())
        content_terms = set(content_lower.split())
        
        common_terms = query_terms.intersection(content_terms)
        if common_terms:
            explanations.append(f"Contains relevant terms: {', '.join(list(common_terms)[:3])}")
        
        # Check document type relevance
        if query.document_types:
            doc_type = chunk.metadata.get('document_type')
            if doc_type in [dt.value for dt in query.document_types]:
                explanations.append(f"Matches requested document type: {doc_type}")
        
        # Check source relevance
        if query.sources:
            source = chunk.metadata.get('source')
            if source in [s.value for s in query.sources]:
                explanations.append(f"From requested source: {source}")
        
        # Add score information
        explanations.append(f"Similarity score: {score:.2f}")
        
        return "; ".join(explanations) if explanations else "General relevance"
    
    def _extract_legal_citations(self, chunk: DocumentChunk) -> List[str]:
        """Extract legal citations from chunk"""
        citations = []
        content = chunk.content
        
        # Look for common citation patterns
        import re
        patterns = [
            r'ΦΕΚ\s+\d+/\d+/\d+',
            r'Ν\.\s*\d+/\d+',
            r'Αριθμός\s+\d+',
            r'Α\.Π\.\s*\d+',
            r'Directive\s+\d+/\d+/EU',
            r'ISO\s+\d+'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            citations.extend(matches)
        
        return list(set(citations))  # Remove duplicates
    
    def reset_collection(self) -> bool:
        """Reset the entire collection (use with caution)"""
        try:
            self.client.delete_collection("safepack_documents")
            self.collection = self.client.create_collection(
                name="safepack_documents",
                metadata={"description": "SafePack AI legal documents and safety standards"}
            )
            return True
        except Exception as e:
            print(f"Error resetting collection: {e}")
            return False
