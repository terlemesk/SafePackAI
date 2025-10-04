"""
Document retriever for finding relevant legal documents and safety standards
"""

from typing import List, Dict, Any, Optional
from .vector_store import VectorStore
from .models import SearchQuery, SearchResult, DocumentType, DocumentSource
from ..perception.models import UserProfile, RiskProfile


class DocumentRetriever:
    """Retrieve relevant documents based on user queries and profiles"""
    
    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store
    
    def retrieve_for_user_query(self, user_input: str, user_profile: UserProfile, 
                               risk_profile: RiskProfile, max_results: int = 10) -> List[SearchResult]:
        """
        Retrieve documents relevant to user query and profile
        
        Args:
            user_input: Original user input
            user_profile: Classified user profile
            risk_profile: Risk assessment
            max_results: Maximum number of results
            
        Returns:
            List of relevant search results
        """
        # Create multiple search queries for comprehensive results
        queries = self._create_search_queries(user_input, user_profile, risk_profile)
        
        all_results = []
        seen_docs = set()
        
        for query in queries:
            results = self.vector_store.search(query)
            
            # Add unique results
            for result in results:
                if result.document.id not in seen_docs:
                    all_results.append(result)
                    seen_docs.add(result.document.id)
        
        # Sort by relevance score and return top results
        all_results.sort(key=lambda x: x.score, reverse=True)
        return all_results[:max_results]
    
    def retrieve_by_regulatory_class(self, regulatory_class: str, 
                                   business_sector: Optional[str] = None,
                                   max_results: int = 10) -> List[SearchResult]:
        """
        Retrieve documents based on regulatory classification
        
        Args:
            regulatory_class: Regulatory classification level
            business_sector: Specific business sector
            max_results: Maximum number of results
            
        Returns:
            List of relevant search results
        """
        query_parts = [f"{regulatory_class} regulatory requirements"]
        
        if business_sector:
            query_parts.append(f"{business_sector} safety standards")
        
        query_text = " ".join(query_parts)
        
        search_query = SearchQuery(
            query_text=query_text,
            document_types=[DocumentType.LEGAL_REGULATION, DocumentType.SAFETY_STANDARD],
            max_results=max_results,
            min_score=0.7
        )
        
        return self.vector_store.search(search_query)
    
    def retrieve_by_risk_type(self, risk_types: List[str], 
                             user_type: str = "individual",
                             max_results: int = 10) -> List[SearchResult]:
        """
        Retrieve documents based on specific risk types
        
        Args:
            risk_types: List of risk types
            user_type: Type of user (individual, business, organization)
            max_results: Maximum number of results
            
        Returns:
            List of relevant search results
        """
        query_parts = []
        
        for risk_type in risk_types:
            query_parts.append(f"{risk_type} prevention equipment")
            query_parts.append(f"{risk_type} first aid requirements")
        
        query_parts.append(f"{user_type} safety requirements")
        
        query_text = " ".join(query_parts)
        
        search_query = SearchQuery(
            query_text=query_text,
            document_types=[DocumentType.LEGAL_REGULATION, DocumentType.GUIDANCE_DOCUMENT],
            max_results=max_results,
            min_score=0.6
        )
        
        return self.vector_store.search(search_query)
    
    def retrieve_by_business_sector(self, business_sector: str, 
                                   facilities: List[str] = None,
                                   max_results: int = 10) -> List[SearchResult]:
        """
        Retrieve documents specific to business sector
        
        Args:
            business_sector: Business sector
            facilities: List of facilities
            max_results: Maximum number of results
            
        Returns:
            List of relevant search results
        """
        query_parts = [f"{business_sector} safety regulations"]
        query_parts.append(f"{business_sector} first aid requirements")
        
        if facilities:
            for facility in facilities:
                query_parts.append(f"{facility} safety equipment")
                query_parts.append(f"{facility} emergency procedures")
        
        query_text = " ".join(query_parts)
        
        search_query = SearchQuery(
            query_text=query_text,
            document_types=[DocumentType.LEGAL_REGULATION, DocumentType.SAFETY_STANDARD],
            max_results=max_results,
            min_score=0.7
        )
        
        return self.vector_store.search(search_query)
    
    def retrieve_maritime_documents(self, vessel_type: str = None,
                                   max_results: int = 10) -> List[SearchResult]:
        """
        Retrieve maritime-specific safety documents
        
        Args:
            vessel_type: Type of vessel
            max_results: Maximum number of results
            
        Returns:
            List of relevant search results
        """
        query_parts = ["maritime safety requirements", "ship first aid equipment"]
        
        if vessel_type:
            query_parts.append(f"{vessel_type} safety standards")
        
        query_text = " ".join(query_parts)
        
        search_query = SearchQuery(
            query_text=query_text,
            document_types=[DocumentType.LEGAL_REGULATION, DocumentType.SAFETY_STANDARD],
            sources=[DocumentSource.FEK, DocumentSource.EU_LEX],
            max_results=max_results,
            min_score=0.8
        )
        
        return self.vector_store.search(search_query)
    
    def retrieve_construction_documents(self, project_size: str = "medium",
                                      max_results: int = 10) -> List[SearchResult]:
        """
        Retrieve construction-specific safety documents
        
        Args:
            project_size: Size of construction project
            max_results: Maximum number of results
            
        Returns:
            List of relevant search results
        """
        query_parts = [
            "construction site safety",
            "construction first aid requirements",
            f"{project_size} construction project safety"
        ]
        
        query_text = " ".join(query_parts)
        
        search_query = SearchQuery(
            query_text=query_text,
            document_types=[DocumentType.LEGAL_REGULATION, DocumentType.SAFETY_STANDARD],
            max_results=max_results,
            min_score=0.7
        )
        
        return self.vector_store.search(search_query)
    
    def _create_search_queries(self, user_input: str, user_profile: UserProfile, 
                              risk_profile: RiskProfile) -> List[SearchQuery]:
        """Create multiple search queries for comprehensive retrieval"""
        queries = []
        
        # 1. General query based on user input
        queries.append(SearchQuery(
            query_text=user_input,
            user_profile=user_profile.model_dump(),
            risk_profile=risk_profile.model_dump(),
            max_results=5,
            min_score=0.5
        ))
        
        # 2. Business sector specific query
        if user_profile.business_sector:
            sector_query = f"{user_profile.business_sector.value} safety requirements first aid equipment"
            queries.append(SearchQuery(
                query_text=sector_query,
                document_types=[DocumentType.LEGAL_REGULATION],
                max_results=5,
                min_score=0.6
            ))
        
        # 3. Risk-specific queries
        for risk in risk_profile.primary_risks:
            risk_query = f"{risk.value} prevention equipment first aid requirements"
            queries.append(SearchQuery(
                query_text=risk_query,
                document_types=[DocumentType.LEGAL_REGULATION, DocumentType.GUIDANCE_DOCUMENT],
                max_results=3,
                min_score=0.6
            ))
        
        # 4. Regulatory class specific query
        reg_query = f"{user_profile.regulatory_class.value} regulatory requirements safety equipment"
        queries.append(SearchQuery(
            query_text=reg_query,
            document_types=[DocumentType.LEGAL_REGULATION],
            max_results=5,
            min_score=0.7
        ))
        
        # 5. Facility-specific queries
        for facility in user_profile.facilities:
            facility_query = f"{facility} safety equipment emergency procedures"
            queries.append(SearchQuery(
                query_text=facility_query,
                document_types=[DocumentType.LEGAL_REGULATION, DocumentType.SAFETY_STANDARD],
                max_results=3,
                min_score=0.6
            ))
        
        return queries
    
    def get_related_documents(self, document_id: str, max_results: int = 5) -> List[SearchResult]:
        """
        Get documents related to a specific document
        
        Args:
            document_id: ID of the reference document
            max_results: Maximum number of related documents
            
        Returns:
            List of related search results
        """
        # Get the reference document
        reference_doc = self.vector_store.get_document_by_id(document_id)
        if not reference_doc:
            return []
        
        # Create search query based on document content
        query_text = f"{reference_doc.title} {reference_doc.content[:500]}"
        
        search_query = SearchQuery(
            query_text=query_text,
            max_results=max_results + 1,  # +1 to account for the reference document itself
            min_score=0.6
        )
        
        results = self.vector_store.search(search_query)
        
        # Filter out the reference document itself
        return [r for r in results if r.document.id != document_id][:max_results]
