"""
User classification system using GPT-4 for natural language understanding
"""

import json
import time
from typing import Dict, Any, List, Optional
from openai import OpenAI
from .models import (
    UserProfile, RiskProfile, ClassificationResult,
    UserType, BusinessSector, RiskType, RegulatoryClass
)


class UserClassifier:
    """Main classifier for user input analysis"""
    
    def __init__(self, openai_api_key: str, model: str = "gpt-4-turbo-preview"):
        self.client = OpenAI(api_key=openai_api_key)
        self.model = model
        
    def classify_user(self, user_input: str) -> ClassificationResult:
        """
        Classify user input and extract profile information
        
        Args:
            user_input: Raw user text input
            
        Returns:
            ClassificationResult with user profile and risk assessment
        """
        start_time = time.time()
        
        # Step 1: Extract structured information
        extracted_data = self._extract_information(user_input)
        
        # Step 2: Classify user type and business sector
        user_profile = self._classify_user_profile(user_input, extracted_data)
        
        # Step 3: Assess risks
        risk_profile = self._assess_risks(user_input, user_profile)
        
        # Step 4: Determine regulatory class
        user_profile.regulatory_class = self._determine_regulatory_class(user_profile, risk_profile)
        
        processing_time = time.time() - start_time
        
        return ClassificationResult(
            user_profile=user_profile,
            risk_profile=risk_profile,
            processing_time=processing_time,
            confidence=self._calculate_confidence(user_profile, risk_profile)
        )
    
    def _extract_information(self, user_input: str) -> Dict[str, Any]:
        """Extract structured information from user input"""
        
        system_prompt = """
        You are an expert at extracting structured information from natural language queries about safety equipment needs.
        
        Extract the following information from the user input:
        - User type (individual, business, organization)
        - Business sector if applicable
        - Specific business type (hotel, office, school, etc.)
        - Number of employees/rooms/people
        - Facilities mentioned (pool, restaurant, gym, etc.)
        - Location or context
        - Activity type
        - Any specific risks mentioned
        
        Respond with a JSON object containing the extracted information.
        Use null for missing information.
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Extract information from: {user_input}"}
                ],
                temperature=0.1,
                max_tokens=500
            )
            
            content = response.choices[0].message.content
            return json.loads(content)
            
        except Exception as e:
            print(f"Error in information extraction: {e}")
            return {}
    
    def _classify_user_profile(self, user_input: str, extracted_data: Dict[str, Any]) -> UserProfile:
        """Classify user profile based on extracted data"""
        
        # Determine user type
        user_type = self._determine_user_type(extracted_data)
        
        # Determine business sector
        business_sector = self._determine_business_sector(extracted_data)
        
        # Extract business-specific attributes
        employee_count = extracted_data.get("employee_count")
        room_count = extracted_data.get("room_count")
        facilities = extracted_data.get("facilities", [])
        
        # Determine if public access
        public_access = self._determine_public_access(extracted_data, user_type)
        
        return UserProfile(
            user_type=user_type,
            business_sector=business_sector,
            business_subtype=extracted_data.get("business_type"),
            employee_count=employee_count,
            room_count=room_count,
            facilities=facilities,
            public_access=public_access,
            location=extracted_data.get("location"),
            indoor_outdoor=extracted_data.get("indoor_outdoor"),
            activity_type=extracted_data.get("activity_type"),
            raw_input=user_input,
            extracted_entities=extracted_data
        )
    
    def _assess_risks(self, user_input: str, user_profile: UserProfile) -> RiskProfile:
        """Assess risks based on user profile and input"""
        
        system_prompt = """
        You are a safety expert analyzing potential risks for first aid and safety equipment needs.
        
        Based on the user profile and input, identify:
        1. Primary risks (most likely to occur)
        2. Secondary risks (possible but less likely)
        3. Risk level (low, medium, high, critical)
        4. Environment factors that increase risk
        5. Population factors (age, activity level, etc.)
        6. Regulatory requirements that apply
        
        Consider Greek regulations and common safety standards.
        
        Respond with a JSON object containing the risk assessment.
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"""
                    User Profile: {user_profile.model_dump_json()}
                    User Input: {user_input}
                    
                    Assess the risks and provide recommendations.
                    """}
                ],
                temperature=0.2,
                max_tokens=800
            )
            
            content = response.choices[0].message.content
            risk_data = json.loads(content)
            
            return RiskProfile(
                primary_risks=[RiskType(risk) for risk in risk_data.get("primary_risks", [])],
                secondary_risks=[RiskType(risk) for risk in risk_data.get("secondary_risks", [])],
                risk_level=risk_data.get("risk_level", "medium"),
                environment_factors=risk_data.get("environment_factors", []),
                population_factors=risk_data.get("population_factors", []),
                regulatory_requirements=risk_data.get("regulatory_requirements", [])
            )
            
        except Exception as e:
            print(f"Error in risk assessment: {e}")
            # Return default risk profile
            return RiskProfile(
                primary_risks=[RiskType.CUTS, RiskType.BURNS],
                secondary_risks=[RiskType.FRACTURES],
                risk_level="medium",
                environment_factors=["general workplace"],
                population_factors=["adults"],
                regulatory_requirements=["basic first aid"]
            )
    
    def _determine_user_type(self, extracted_data: Dict[str, Any]) -> UserType:
        """Determine user type from extracted data"""
        user_type_str = extracted_data.get("user_type", "").lower()
        
        if "business" in user_type_str or "company" in user_type_str or "hotel" in user_type_str:
            return UserType.BUSINESS
        elif "organization" in user_type_str or "school" in user_type_str:
            return UserType.ORGANIZATION
        else:
            return UserType.INDIVIDUAL
    
    def _determine_business_sector(self, extracted_data: Dict[str, Any]) -> Optional[BusinessSector]:
        """Determine business sector from extracted data"""
        sector_str = extracted_data.get("business_sector", "").lower()
        
        sector_mapping = {
            "hospitality": BusinessSector.HOSPITALITY,
            "hotel": BusinessSector.HOSPITALITY,
            "restaurant": BusinessSector.HOSPITALITY,
            "education": BusinessSector.EDUCATION,
            "school": BusinessSector.EDUCATION,
            "healthcare": BusinessSector.HEALTHCARE,
            "hospital": BusinessSector.HEALTHCARE,
            "construction": BusinessSector.CONSTRUCTION,
            "manufacturing": BusinessSector.MANUFACTURING,
            "office": BusinessSector.OFFICE,
            "retail": BusinessSector.RETAIL,
            "sports": BusinessSector.SPORTS,
            "gym": BusinessSector.SPORTS,
            "transportation": BusinessSector.TRANSPORTATION,
            "tourism": BusinessSector.TOURISM,
            "maritime": BusinessSector.MARITIME,
            "ship": BusinessSector.MARITIME
        }
        
        for keyword, sector in sector_mapping.items():
            if keyword in sector_str:
                return sector
                
        return None
    
    def _determine_public_access(self, extracted_data: Dict[str, Any], user_type: UserType) -> bool:
        """Determine if the facility has public access"""
        if user_type == UserType.INDIVIDUAL:
            return False
            
        # Check for public access indicators
        public_indicators = ["public", "customers", "guests", "visitors", "pool", "restaurant", "gym"]
        facilities = extracted_data.get("facilities", [])
        
        for facility in facilities:
            if any(indicator in facility.lower() for indicator in public_indicators):
                return True
                
        return False
    
    def _determine_regulatory_class(self, user_profile: UserProfile, risk_profile: RiskProfile) -> RegulatoryClass:
        """Determine regulatory classification level"""
        
        # Maritime special case
        if user_profile.business_sector == BusinessSector.MARITIME:
            return RegulatoryClass.MARITIME
            
        # Construction special case
        if user_profile.business_sector == BusinessSector.CONSTRUCTION:
            return RegulatoryClass.CONSTRUCTION
            
        # High-risk environments
        if risk_profile.risk_level == "critical" or user_profile.public_access:
            return RegulatoryClass.CRITICAL
            
        # Enhanced requirements for larger facilities
        if (user_profile.employee_count and user_profile.employee_count > 20) or \
           (user_profile.room_count and user_profile.room_count > 10):
            return RegulatoryClass.ENHANCED
            
        # Standard business requirements
        if user_profile.user_type in [UserType.BUSINESS, UserType.ORGANIZATION]:
            return RegulatoryClass.STANDARD
            
        # Minimal for individuals
        return RegulatoryClass.MINIMAL
    
    def _calculate_confidence(self, user_profile: UserProfile, risk_profile: RiskProfile) -> float:
        """Calculate confidence score for the classification"""
        confidence = 0.5  # Base confidence
        
        # Increase confidence based on extracted information
        if user_profile.business_sector:
            confidence += 0.2
        if user_profile.employee_count or user_profile.room_count:
            confidence += 0.1
        if user_profile.facilities:
            confidence += 0.1
        if risk_profile.primary_risks:
            confidence += 0.1
            
        return min(confidence, 1.0)
