"""
API request/response models
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


class RecommendationRequest(BaseModel):
    """Request model for safety recommendations"""
    user_input: str = Field(..., description="User's natural language input describing their needs")
    user_type: Optional[str] = Field(None, description="Type of user (individual, business, organization)")
    business_sector: Optional[str] = Field(None, description="Business sector if applicable")
    location: Optional[str] = Field(None, description="Location or context")
    include_cost_analysis: bool = Field(True, description="Whether to include cost analysis")
    include_product_suggestions: bool = Field(True, description="Whether to include product suggestions")


class EquipmentItemResponse(BaseModel):
    """Equipment item in API response"""
    name: str
    description: str
    category: str
    requirement_type: str
    quantity: Optional[int] = None
    specifications: Optional[str] = None
    legal_citations: List[str] = Field(default_factory=list)
    covered_risks: List[str] = Field(default_factory=list)
    usage_instructions: Optional[str] = None
    product_suggestions: List[Dict[str, Any]] = Field(default_factory=list)


class CostAnalysisResponse(BaseModel):
    """Cost analysis in API response"""
    mandatory_equipment_cost: float
    recommended_equipment_cost: float
    optional_equipment_cost: float
    training_costs: float
    maintenance_costs: float
    total_estimated_cost: float
    cost_breakdown: Dict[str, float] = Field(default_factory=dict)
    cost_justification: List[str] = Field(default_factory=list)
    roi_considerations: List[str] = Field(default_factory=list)


class RecommendationResponse(BaseModel):
    """Response model for safety recommendations"""
    success: bool
    message: str
    
    # User classification
    user_profile: Dict[str, Any] = Field(default_factory=dict)
    risk_profile: Dict[str, Any] = Field(default_factory=dict)
    
    # Compliance analysis
    compliance_level: str
    compliance_score: float
    legal_analysis: str
    
    # Equipment recommendations
    mandatory_equipment: List[EquipmentItemResponse] = Field(default_factory=list)
    recommended_equipment: List[EquipmentItemResponse] = Field(default_factory=list)
    optional_equipment: List[EquipmentItemResponse] = Field(default_factory=list)
    
    # Additional requirements
    training_requirements: List[str] = Field(default_factory=list)
    emergency_procedures: List[str] = Field(default_factory=list)
    maintenance_requirements: List[str] = Field(default_factory=list)
    
    # Legal information
    applicable_laws: List[str] = Field(default_factory=list)
    compliance_deadlines: List[str] = Field(default_factory=list)
    inspection_requirements: List[str] = Field(default_factory=list)
    
    # Warnings and considerations
    warnings: List[str] = Field(default_factory=list)
    special_considerations: List[str] = Field(default_factory=list)
    next_steps: List[str] = Field(default_factory=list)
    
    # Cost analysis
    cost_analysis: Optional[CostAnalysisResponse] = None
    
    # Processing information
    processing_time: float
    confidence_score: float
    sources_consulted: List[str] = Field(default_factory=list)
    
    # Timestamp
    timestamp: datetime = Field(default_factory=datetime.now)


class ChatRequest(BaseModel):
    """Request model for chat interface"""
    message: str = Field(..., description="User's chat message")
    conversation_id: Optional[str] = Field(None, description="Conversation ID for context")
    user_context: Optional[Dict[str, Any]] = Field(None, description="Additional user context")


class ChatResponse(BaseModel):
    """Response model for chat interface"""
    success: bool
    message: str
    response: str
    conversation_id: str
    recommendations: Optional[RecommendationResponse] = None
    timestamp: datetime = Field(default_factory=datetime.now)


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    timestamp: datetime = Field(default_factory=datetime.now)
    services: Dict[str, str] = Field(default_factory=dict)


class DocumentUploadRequest(BaseModel):
    """Request model for document upload"""
    document_type: str = Field(..., description="Type of document")
    source: str = Field(..., description="Source of document")
    title: Optional[str] = Field(None, description="Document title")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class DocumentUploadResponse(BaseModel):
    """Response model for document upload"""
    success: bool
    message: str
    document_id: str
    chunks_created: int
    processing_time: float
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)


class SearchRequest(BaseModel):
    """Request model for document search"""
    query: str = Field(..., description="Search query")
    document_types: List[str] = Field(default_factory=list, description="Filter by document types")
    sources: List[str] = Field(default_factory=list, description="Filter by sources")
    max_results: int = Field(10, description="Maximum number of results")
    min_score: float = Field(0.5, description="Minimum relevance score")


class SearchResultResponse(BaseModel):
    """Search result in API response"""
    document_id: str
    title: str
    content: str
    score: float
    relevance_explanation: str
    legal_citations: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class SearchResponse(BaseModel):
    """Response model for document search"""
    success: bool
    message: str
    results: List[SearchResultResponse] = Field(default_factory=list)
    total_results: int
    processing_time: float
    timestamp: datetime = Field(default_factory=datetime.now)
