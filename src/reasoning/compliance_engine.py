"""
Compliance engine for matching user profiles to legal requirements
"""

import json
import time
from typing import List, Dict, Any, Optional
from openai import OpenAI
from .models import ComplianceResult, SafetyRecommendation, EquipmentItem, LegalAnalysis, RiskMitigation
from ..perception.models import UserProfile, RiskProfile
from ..rag.models import SearchResult


class ComplianceEngine:
    """Main compliance analysis engine using GPT-4"""
    
    def __init__(self, openai_api_key: str, model: str = "gpt-4-turbo-preview"):
        self.client = OpenAI(api_key=openai_api_key)
        self.model = model
        
        # System prompt for compliance analysis
        self.system_prompt = """
        You are SafePack AI, a specialized compliance assistant for FirstAidShop.gr, a Greek e-commerce platform for certified first aid kits and safety equipment.

        Your role is to analyze user profiles and risk assessments against Greek and EU regulations to provide accurate, legally-compliant safety equipment recommendations.

        CRITICAL REQUIREMENTS:
        1. NEVER fabricate laws or regulations - only cite real ones
        2. Always respond in formal Greek (Ελληνικά)
        3. Mark uncertainty clearly when you're not certain about legal requirements
        4. Provide specific legal citations (ΦΕΚ numbers, EU directives, etc.)
        5. Distinguish between mandatory requirements and recommendations
        6. Consider both Greek national law and EU regulations

        When analyzing compliance:
        - Identify applicable regulations based on user type, business sector, and risk profile
        - Determine mandatory vs. recommended equipment
        - Provide specific legal citations
        - Consider facility-specific requirements (pools, restaurants, etc.)
        - Account for employee count and public access requirements
        - Include training and maintenance requirements

        Always structure your response as a JSON object with the required fields.
        """
    
    def analyze_compliance(self, user_profile: UserProfile, risk_profile: RiskProfile, 
                          search_results: List[SearchResult]) -> ComplianceResult:
        """
        Analyze compliance requirements based on user profile and retrieved documents
        
        Args:
            user_profile: Classified user profile
            risk_profile: Risk assessment
            search_results: Retrieved legal documents
            
        Returns:
            ComplianceResult with detailed analysis
        """
        start_time = time.time()
        
        # Prepare context for GPT analysis
        context = self._prepare_analysis_context(user_profile, risk_profile, search_results)
        
        # Generate compliance analysis
        analysis = self._generate_compliance_analysis(context)
        
        # Create safety recommendation
        safety_recommendation = self._create_safety_recommendation(analysis, user_profile, risk_profile)
        
        # Calculate compliance score
        compliance_score = self._calculate_compliance_score(analysis, user_profile)
        
        processing_time = time.time() - start_time
        
        return ComplianceResult(
            user_profile=user_profile.model_dump(),
            risk_profile=risk_profile.model_dump(),
            compliance_level=self._determine_compliance_level(compliance_score),
            compliance_score=compliance_score,
            safety_recommendation=safety_recommendation,
            legal_analysis=analysis.get("legal_analysis", ""),
            regulatory_gaps=analysis.get("regulatory_gaps", []),
            enforcement_risks=analysis.get("enforcement_risks", []),
            processing_time=processing_time,
            confidence_score=analysis.get("confidence_score", 0.8),
            sources_consulted=[result.document.title for result in search_results]
        )
    
    def _prepare_analysis_context(self, user_profile: UserProfile, risk_profile: RiskProfile, 
                                 search_results: List[SearchResult]) -> Dict[str, Any]:
        """Prepare context for GPT analysis"""
        
        # Extract relevant legal content
        legal_content = []
        for result in search_results:
            legal_content.append({
                "title": result.document.title,
                "content": result.document.content[:1000],  # Limit content length
                "citations": result.legal_citations,
                "relevance": result.relevance_explanation,
                "score": result.score
            })
        
        return {
            "user_profile": {
                "user_type": user_profile.user_type.value,
                "business_sector": user_profile.business_sector.value if user_profile.business_sector else None,
                "business_subtype": user_profile.business_subtype,
                "employee_count": user_profile.employee_count,
                "room_count": user_profile.room_count,
                "facilities": user_profile.facilities,
                "public_access": user_profile.public_access,
                "regulatory_class": user_profile.regulatory_class.value,
                "location": user_profile.location
            },
            "risk_profile": {
                "primary_risks": [risk.value for risk in risk_profile.primary_risks],
                "secondary_risks": [risk.value for risk in risk_profile.secondary_risks],
                "risk_level": risk_profile.risk_level,
                "environment_factors": risk_profile.environment_factors,
                "population_factors": risk_profile.population_factors
            },
            "legal_documents": legal_content,
            "raw_input": user_profile.raw_input
        }
    
    def _generate_compliance_analysis(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate compliance analysis using GPT-4"""
        
        user_prompt = f"""
        Analyze the following user profile and risk assessment against Greek and EU safety regulations:

        USER PROFILE:
        {json.dumps(context['user_profile'], indent=2)}

        RISK PROFILE:
        {json.dumps(context['risk_profile'], indent=2)}

        RELEVANT LEGAL DOCUMENTS:
        {json.dumps(context['legal_documents'], indent=2)}

        ORIGINAL USER INPUT:
        {context['raw_input']}

        Provide a comprehensive compliance analysis in JSON format with the following structure:
        {{
            "legal_analysis": "Detailed analysis of applicable laws and regulations",
            "mandatory_equipment": [
                {{
                    "name": "Equipment name",
                    "description": "Description and purpose",
                    "category": "equipment_category",
                    "requirement_type": "mandatory",
                    "quantity": 1,
                    "legal_citations": ["ΦΕΚ B/1234/2023", "EU Directive 89/391/EEC"],
                    "covered_risks": ["burns", "cuts"],
                    "usage_instructions": "How to use this equipment"
                }}
            ],
            "recommended_equipment": [
                {{
                    "name": "Equipment name",
                    "description": "Description and purpose",
                    "category": "equipment_category",
                    "requirement_type": "recommended",
                    "quantity": 1,
                    "legal_citations": ["ΦΕΚ B/1234/2023"],
                    "covered_risks": ["cardiac_arrest"],
                    "usage_instructions": "How to use this equipment"
                }}
            ],
            "optional_equipment": [
                {{
                    "name": "Equipment name",
                    "description": "Description and purpose",
                    "category": "equipment_category",
                    "requirement_type": "optional",
                    "quantity": 1,
                    "legal_citations": [],
                    "covered_risks": ["snake_bites"],
                    "usage_instructions": "How to use this equipment"
                }}
            ],
            "training_requirements": ["First aid training", "CPR certification"],
            "emergency_procedures": ["Emergency contact procedures", "Evacuation plans"],
            "maintenance_requirements": ["Monthly equipment checks", "Annual certification renewal"],
            "applicable_laws": ["ΦΕΚ B/1234/2023", "EU Directive 89/391/EEC"],
            "compliance_deadlines": ["Immediate implementation required"],
            "inspection_requirements": ["Annual safety inspection"],
            "warnings": ["Important safety warnings"],
            "special_considerations": ["Special circumstances to consider"],
            "regulatory_gaps": ["Areas where regulations may be unclear"],
            "enforcement_risks": ["Risks of non-compliance"],
            "confidence_score": 0.85
        }}

        Remember:
        - Only cite real laws and regulations
        - Distinguish clearly between mandatory and recommended items
        - Provide specific legal citations
        - Consider the specific context (hotel with pool, office, etc.)
        - Respond in formal Greek for the legal_analysis field
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.1,
                max_tokens=3000
            )
            
            content = response.choices[0].message.content
            return json.loads(content)
            
        except Exception as e:
            print(f"Error in compliance analysis: {e}")
            return self._get_default_analysis()
    
    def _create_safety_recommendation(self, analysis: Dict[str, Any], 
                                    user_profile: UserProfile, 
                                    risk_profile: RiskProfile) -> SafetyRecommendation:
        """Create safety recommendation from analysis"""
        
        # Convert equipment lists
        mandatory_equipment = [
            EquipmentItem(**item) for item in analysis.get("mandatory_equipment", [])
        ]
        recommended_equipment = [
            EquipmentItem(**item) for item in analysis.get("recommended_equipment", [])
        ]
        optional_equipment = [
            EquipmentItem(**item) for item in analysis.get("optional_equipment", [])
        ]
        
        return SafetyRecommendation(
            user_profile_summary=f"{user_profile.user_type.value} - {user_profile.business_sector.value if user_profile.business_sector else 'General use'}",
            risk_assessment_summary=f"Primary risks: {', '.join([r.value for r in risk_profile.primary_risks])}",
            mandatory_equipment=mandatory_equipment,
            recommended_equipment=recommended_equipment,
            optional_equipment=optional_equipment,
            training_requirements=analysis.get("training_requirements", []),
            emergency_procedures=analysis.get("emergency_procedures", []),
            maintenance_requirements=analysis.get("maintenance_requirements", []),
            applicable_laws=analysis.get("applicable_laws", []),
            compliance_deadlines=analysis.get("compliance_deadlines", []),
            inspection_requirements=analysis.get("inspection_requirements", []),
            warnings=analysis.get("warnings", []),
            special_considerations=analysis.get("special_considerations", []),
            next_steps=self._generate_next_steps(analysis, user_profile)
        )
    
    def _generate_next_steps(self, analysis: Dict[str, Any], user_profile: UserProfile) -> List[str]:
        """Generate next steps for the user"""
        next_steps = []
        
        # Immediate actions
        if analysis.get("mandatory_equipment"):
            next_steps.append("Αγορά υποχρεωτικού εξοπλισμού πρώτων βοηθειών")
        
        if analysis.get("training_requirements"):
            next_steps.append("Οργάνωση εκπαίδευσης προσωπικού")
        
        # Compliance actions
        if user_profile.user_type.value == "business":
            next_steps.append("Ενημέρωση εργαζομένων για διαδικασίες ασφαλείας")
            next_steps.append("Δημιουργία έκτακτου σχεδίου")
        
        # Documentation
        next_steps.append("Τήρηση αρχείου εξοπλισμού και συντήρησης")
        
        return next_steps
    
    def _calculate_compliance_score(self, analysis: Dict[str, Any], user_profile: UserProfile) -> float:
        """Calculate compliance score based on analysis"""
        score = 0.5  # Base score
        
        # Increase score based on mandatory equipment coverage
        mandatory_count = len(analysis.get("mandatory_equipment", []))
        if mandatory_count > 0:
            score += 0.3
        
        # Increase score based on training requirements
        if analysis.get("training_requirements"):
            score += 0.1
        
        # Increase score based on legal citations
        if analysis.get("applicable_laws"):
            score += 0.1
        
        return min(score, 1.0)
    
    def _determine_compliance_level(self, score: float) -> str:
        """Determine compliance level based on score"""
        if score >= 0.8:
            return "compliant"
        elif score >= 0.6:
            return "partially_compliant"
        else:
            return "non_compliant"
    
    def _get_default_analysis(self) -> Dict[str, Any]:
        """Get default analysis in case of error"""
        return {
            "legal_analysis": "Ανάλυση συμμόρφωσης με τους κανονισμούς ασφαλείας",
            "mandatory_equipment": [
                {
                    "name": "Βασικό κιτ πρώτων βοηθειών",
                    "description": "Βασικός εξοπλισμός για πρώτες βοήθειες",
                    "category": "first_aid_basic",
                    "requirement_type": "mandatory",
                    "quantity": 1,
                    "legal_citations": ["Γενικοί κανονισμοί ασφαλείας"],
                    "covered_risks": ["cuts", "burns"],
                    "usage_instructions": "Χρήση σύμφωνα με τις οδηγίες του κατασκευαστή"
                }
            ],
            "recommended_equipment": [],
            "optional_equipment": [],
            "training_requirements": ["Εκπαίδευση πρώτων βοηθειών"],
            "emergency_procedures": ["Διαδικασίες έκτακτης ανάγκης"],
            "maintenance_requirements": ["Συντήρηση εξοπλισμού"],
            "applicable_laws": ["Γενικοί κανονισμοί ασφαλείας"],
            "compliance_deadlines": ["Άμεση εφαρμογή"],
            "inspection_requirements": ["Ετήσια επιθεώρηση"],
            "warnings": ["Σημαντικές προειδοποιήσεις ασφαλείας"],
            "special_considerations": ["Ειδικές περιστάσεις"],
            "regulatory_gaps": [],
            "enforcement_risks": [],
            "confidence_score": 0.5
        }
