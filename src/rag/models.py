"""
Data models for RAG system
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class DocumentType(str, Enum):
    """Types of documents in the system"""
    LEGAL_REGULATION = "legal_regulation"  # ΦΕΚ, EU directives
    SAFETY_STANDARD = "safety_standard"    # ISO standards
    GUIDANCE_DOCUMENT = "guidance_document"  # Best practices
    PRODUCT_INFO = "product_info"          # Product specifications


class DocumentSource(str, Enum):
    """Sources of documents"""
    FEK = "fek"                    # ΦΕΚ (Greek Government Gazette)
    EU_LEX = "eu_lex"             # EU Legal Database
    MINISTRY_HEALTH = "ministry_health"  # Greek Ministry of Health
    MINISTRY_LABOR = "ministry_labor"    # Greek Ministry of Labor
    ISO = "iso"                   # ISO Standards
    WHO = "who"                   # World Health Organization
    MANUAL = "manual"             # Manually added


class Document(BaseModel):
    """Base document model"""
    id: str
    title: str
    content: str
    document_type: DocumentType
    source: DocumentSource
    url: Optional[str] = None
    file_path: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    # Chunking information
    chunk_index: Optional[int] = None
    total_chunks: Optional[int] = None
    chunk_text: Optional[str] = None


class LegalDocument(Document):
    """Specialized model for legal documents"""
    document_type: DocumentType = DocumentType.LEGAL_REGULATION
    
    # Legal-specific fields
    law_number: Optional[str] = None
    publication_date: Optional[datetime] = None
    effective_date: Optional[datetime] = None
    authority: Optional[str] = None  # Issuing authority
    
    # Applicability
    applicable_sectors: List[str] = Field(default_factory=list)
    applicable_business_types: List[str] = Field(default_factory=list)
    employee_threshold: Optional[int] = None  # Minimum employees for applicability
    public_access_required: bool = False
    
    # Requirements
    mandatory_equipment: List[str] = Field(default_factory=list)
    recommended_equipment: List[str] = Field(default_factory=list)
    training_requirements: List[str] = Field(default_factory=list)
    
    # Risk coverage
    covered_risks: List[str] = Field(default_factory=list)
    risk_level: Optional[str] = None  # low, medium, high, critical


class SearchResult(BaseModel):
    """Result from document search"""
    document: Document
    score: float
    relevance_explanation: str
    matched_sections: List[str] = Field(default_factory=list)
    legal_citations: List[str] = Field(default_factory=list)


class SearchQuery(BaseModel):
    """Search query model"""
    query_text: str
    user_profile: Optional[Dict[str, Any]] = None
    risk_profile: Optional[Dict[str, Any]] = None
    document_types: List[DocumentType] = Field(default_factory=list)
    sources: List[DocumentSource] = Field(default_factory=list)
    max_results: int = 10
    min_score: float = 0.5


class DocumentChunk(BaseModel):
    """Document chunk for vector storage"""
    id: str
    document_id: str
    chunk_index: int
    content: str
    embedding: Optional[List[float]] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    # Legal-specific chunk metadata
    section_title: Optional[str] = None
    article_number: Optional[str] = None
    paragraph_number: Optional[str] = None
    legal_citation: Optional[str] = None


class ProcessingResult(BaseModel):
    """Result of document processing"""
    document_id: str
    chunks_created: int
    processing_time: float
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    metadata_extracted: Dict[str, Any] = Field(default_factory=dict)
