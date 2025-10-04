"""
Data models for user classification and risk profiling
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class UserType(str, Enum):
    """Types of users"""
    INDIVIDUAL = "individual"
    BUSINESS = "business"
    ORGANIZATION = "organization"


class BusinessSector(str, Enum):
    """Business sectors for classification"""
    HOSPITALITY = "hospitality"
    EDUCATION = "education"
    HEALTHCARE = "healthcare"
    CONSTRUCTION = "construction"
    MANUFACTURING = "manufacturing"
    OFFICE = "office"
    RETAIL = "retail"
    SPORTS = "sports"
    TRANSPORTATION = "transportation"
    TOURISM = "tourism"
    MARITIME = "maritime"
    OTHER = "other"


class RiskType(str, Enum):
    """Types of risks that require safety equipment"""
    BURNS = "burns"
    CUTS = "cuts"
    FRACTURES = "fractures"
    DROWNING = "drowning"
    ELECTRICAL = "electrical"
    FALLS = "falls"
    POISONING = "poisoning"
    ALLERGIC_REACTIONS = "allergic_reactions"
    CARDIAC_ARREST = "cardiac_arrest"
    CHOKING = "choking"
    HEAT_EXHAUSTION = "heat_exhaustion"
    HYPOTHERMIA = "hypothermia"
    SNAKE_BITES = "snake_bites"
    INSECT_STINGS = "insect_stings"
    EYE_INJURIES = "eye_injuries"
    CHEMICAL_EXPOSURE = "chemical_exposure"


class RegulatoryClass(str, Enum):
    """Regulatory classification levels"""
    MINIMAL = "minimal"  # Basic individual use
    STANDARD = "standard"  # Small business/office
    ENHANCED = "enhanced"  # Public access, larger facilities
    CRITICAL = "critical"  # High-risk environments
    MARITIME = "maritime"  # Special maritime regulations
    CONSTRUCTION = "construction"  # Construction site requirements


class UserProfile(BaseModel):
    """Complete user profile with classification results"""
    user_type: UserType
    business_sector: Optional[BusinessSector] = None
    business_subtype: Optional[str] = None
    
    # Business-specific attributes
    employee_count: Optional[int] = None
    room_count: Optional[int] = None
    facilities: List[str] = Field(default_factory=list)
    public_access: bool = False
    
    # Risk assessment
    risk_profile: List[RiskType] = Field(default_factory=list)
    regulatory_class: RegulatoryClass = RegulatoryClass.MINIMAL
    
    # Location and context
    location: Optional[str] = None
    indoor_outdoor: Optional[str] = None
    activity_type: Optional[str] = None
    
    # Confidence scores
    confidence_scores: Dict[str, float] = Field(default_factory=dict)
    
    # Raw input for reference
    raw_input: str
    extracted_entities: Dict[str, Any] = Field(default_factory=dict)


class RiskProfile(BaseModel):
    """Detailed risk assessment"""
    primary_risks: List[RiskType]
    secondary_risks: List[RiskType]
    risk_level: str  # low, medium, high, critical
    environment_factors: List[str]
    population_factors: List[str]
    regulatory_requirements: List[str]


class ClassificationResult(BaseModel):
    """Result of user classification process"""
    user_profile: UserProfile
    risk_profile: RiskProfile
    processing_time: float
    confidence: float
    recommendations: List[str] = Field(default_factory=list)
