"""
Data models for the reasoning engine
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class EquipmentCategory(str, Enum):
    """Categories of safety equipment"""
    FIRST_AID_BASIC = "first_aid_basic"
    FIRST_AID_ADVANCED = "first_aid_advanced"
    BURN_TREATMENT = "burn_treatment"
    CARDIAC_EMERGENCY = "cardiac_emergency"
    RESPIRATORY_EMERGENCY = "respiratory_emergency"
    TRAUMA_CARE = "trauma_care"
    ENVIRONMENTAL_PROTECTION = "environmental_protection"
    FIRE_SAFETY = "fire_safety"
    SPECIALIZED_EQUIPMENT = "specialized_equipment"


class RequirementType(str, Enum):
    """Types of requirements"""
    MANDATORY = "mandatory"      # Legally required
    RECOMMENDED = "recommended"  # Best practice
    OPTIONAL = "optional"        # Nice to have
    CONTEXTUAL = "contextual"    # Depends on specific circumstances


class EquipmentItem(BaseModel):
    """Individual equipment item"""
    name: str
    description: str
    category: EquipmentCategory
    requirement_type: RequirementType
    quantity: Optional[int] = None
    specifications: Optional[str] = None
    
    # Legal references
    legal_citations: List[str] = Field(default_factory=list)
    applicable_regulations: List[str] = Field(default_factory=list)
    
    # Product information
    product_sku: Optional[str] = None
    product_url: Optional[str] = None
    estimated_cost: Optional[float] = None
    
    # Risk coverage
    covered_risks: List[str] = Field(default_factory=list)
    usage_instructions: Optional[str] = None


class SafetyRecommendation(BaseModel):
    """Complete safety recommendation"""
    user_profile_summary: str
    risk_assessment_summary: str
    
    # Equipment recommendations
    mandatory_equipment: List[EquipmentItem] = Field(default_factory=list)
    recommended_equipment: List[EquipmentItem] = Field(default_factory=list)
    optional_equipment: List[EquipmentItem] = Field(default_factory=list)
    
    # Training and procedures
    training_requirements: List[str] = Field(default_factory=list)
    emergency_procedures: List[str] = Field(default_factory=list)
    maintenance_requirements: List[str] = Field(default_factory=list)
    
    # Legal compliance
    applicable_laws: List[str] = Field(default_factory=list)
    compliance_deadlines: List[str] = Field(default_factory=list)
    inspection_requirements: List[str] = Field(default_factory=list)
    
    # Additional information
    warnings: List[str] = Field(default_factory=list)
    special_considerations: List[str] = Field(default_factory=list)
    next_steps: List[str] = Field(default_factory=list)


class ComplianceResult(BaseModel):
    """Result of compliance analysis"""
    user_profile: Dict[str, Any]
    risk_profile: Dict[str, Any]
    
    # Compliance status
    compliance_level: str  # compliant, partially_compliant, non_compliant
    compliance_score: float  # 0.0 to 1.0
    
    # Recommendations
    safety_recommendation: SafetyRecommendation
    
    # Legal analysis
    legal_analysis: str
    regulatory_gaps: List[str] = Field(default_factory=list)
    enforcement_risks: List[str] = Field(default_factory=list)
    
    # Processing information
    processing_time: float
    confidence_score: float
    sources_consulted: List[str] = Field(default_factory=list)


class LegalAnalysis(BaseModel):
    """Detailed legal analysis"""
    applicable_regulations: List[str] = Field(default_factory=list)
    mandatory_requirements: List[str] = Field(default_factory=list)
    recommended_practices: List[str] = Field(default_factory=list)
    compliance_deadlines: List[str] = Field(default_factory=list)
    penalties_for_non_compliance: List[str] = Field(default_factory=list)
    inspection_frequency: Optional[str] = None
    certification_requirements: List[str] = Field(default_factory=list)


class RiskMitigation(BaseModel):
    """Risk mitigation strategies"""
    primary_risks: List[str] = Field(default_factory=list)
    mitigation_strategies: List[str] = Field(default_factory=list)
    emergency_response_plans: List[str] = Field(default_factory=list)
    prevention_measures: List[str] = Field(default_factory=list)
    monitoring_requirements: List[str] = Field(default_factory=list)


class CostAnalysis(BaseModel):
    """Cost analysis for recommendations"""
    mandatory_equipment_cost: float = 0.0
    recommended_equipment_cost: float = 0.0
    optional_equipment_cost: float = 0.0
    training_costs: float = 0.0
    maintenance_costs: float = 0.0
    total_estimated_cost: float = 0.0
    
    cost_breakdown: Dict[str, float] = Field(default_factory=dict)
    cost_justification: List[str] = Field(default_factory=list)
    roi_considerations: List[str] = Field(default_factory=list)
