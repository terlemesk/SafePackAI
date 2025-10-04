"""
Information extraction utilities for parsing user input
"""

import re
from typing import Dict, List, Any, Optional
from .models import UserType, BusinessSector, RiskType


class InformationExtractor:
    """Extract structured information from natural language input"""
    
    def __init__(self):
        self.patterns = self._initialize_patterns()
    
    def _initialize_patterns(self) -> Dict[str, List[str]]:
        """Initialize regex patterns for information extraction"""
        return {
            "numbers": [
                r'\b(\d+)\s*(?:rooms?|bedrooms?)\b',
                r'\b(\d+)\s*(?:employees?|staff|workers?)\b',
                r'\b(\d+)\s*(?:people|persons?|guests?)\b',
                r'\b(\d+)\s*(?:stars?|star)\b',  # Hotel rating
            ],
            "facilities": [
                r'\b(pool|swimming pool)\b',
                r'\b(restaurant|dining|kitchen)\b',
                r'\b(gym|fitness|sports)\b',
                r'\b(spa|wellness)\b',
                r'\b(bar|lounge)\b',
                r'\b(conference|meeting)\b',
                r'\b(parking|garage)\b',
                r'\b(elevator|lift)\b',
            ],
            "business_types": [
                r'\b(hotel|motel|resort)\b',
                r'\b(restaurant|cafe|bar)\b',
                r'\b(office|offices)\b',
                r'\b(school|university|college)\b',
                r'\b(hospital|clinic|medical)\b',
                r'\b(warehouse|factory|plant)\b',
                r'\b(store|shop|retail)\b',
                r'\b(gym|fitness center)\b',
                r'\b(construction site|building site)\b',
                r'\b(ship|vessel|boat)\b',
            ],
            "locations": [
                r'\b(in|at|near)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b',
                r'\b(Athens|Thessaloniki|Patras|Heraklion|Larissa|Volos|Rhodes|Ioannina|Chania|Kavala)\b',
            ],
            "activities": [
                r'\b(hiking|climbing|mountaineering)\b',
                r'\b(camping|outdoor)\b',
                r'\b(swimming|diving)\b',
                r'\b(cycling|biking)\b',
                r'\b(running|jogging)\b',
                r'\b(beach|seaside)\b',
            ],
            "risks": [
                r'\b(burns?|fire|hot)\b',
                r'\b(cuts?|lacerations?|sharp)\b',
                r'\b(fractures?|broken|bones?)\b',
                r'\b(drowning|water|swimming)\b',
                r'\b(electrical|electric|shock)\b',
                r'\b(falls?|falling|height)\b',
                r'\b(poisoning|toxic|chemical)\b',
                r'\b(allergic|allergy|reactions?)\b',
                r'\b(heart|cardiac|CPR)\b',
                r'\b(choking|breathing)\b',
                r'\b(heat|sunstroke|dehydration)\b',
                r'\b(cold|hypothermia|freezing)\b',
                r'\b(snake|bite|venom)\b',
                r'\b(insect|bee|wasp|sting)\b',
                r'\b(eye|vision|chemical)\b',
            ]
        }
    
    def extract_numbers(self, text: str) -> Dict[str, int]:
        """Extract numerical information from text"""
        numbers = {}
        text_lower = text.lower()
        
        for pattern in self.patterns["numbers"]:
            matches = re.findall(pattern, text_lower)
            if matches:
                number = int(matches[0])
                if "room" in pattern:
                    numbers["room_count"] = number
                elif "employee" in pattern or "staff" in pattern or "worker" in pattern:
                    numbers["employee_count"] = number
                elif "people" in pattern or "person" in pattern or "guest" in pattern:
                    numbers["people_count"] = number
                elif "star" in pattern:
                    numbers["rating"] = number
        
        return numbers
    
    def extract_facilities(self, text: str) -> List[str]:
        """Extract facility information from text"""
        facilities = []
        text_lower = text.lower()
        
        for pattern in self.patterns["facilities"]:
            if re.search(pattern, text_lower):
                facilities.append(pattern.split('|')[0])  # Get the first option
        
        return facilities
    
    def extract_business_type(self, text: str) -> Optional[str]:
        """Extract business type from text"""
        text_lower = text.lower()
        
        for pattern in self.patterns["business_types"]:
            match = re.search(pattern, text_lower)
            if match:
                return match.group(1)
        
        return None
    
    def extract_location(self, text: str) -> Optional[str]:
        """Extract location information from text"""
        # First try Greek cities
        for city in ["Athens", "Thessaloniki", "Patras", "Heraklion", "Larissa", 
                     "Volos", "Rhodes", "Ioannina", "Chania", "Kavala"]:
            if city.lower() in text.lower():
                return city
        
        # Then try general location patterns
        for pattern in self.patterns["locations"]:
            matches = re.findall(pattern, text)
            if matches:
                return matches[0][1] if isinstance(matches[0], tuple) else matches[0]
        
        return None
    
    def extract_activity(self, text: str) -> Optional[str]:
        """Extract activity type from text"""
        text_lower = text.lower()
        
        for pattern in self.patterns["activities"]:
            match = re.search(pattern, text_lower)
            if match:
                return match.group(1)
        
        return None
    
    def extract_risks(self, text: str) -> List[str]:
        """Extract risk-related keywords from text"""
        risks = []
        text_lower = text.lower()
        
        for pattern in self.patterns["risks"]:
            if re.search(pattern, text_lower):
                risks.append(pattern.split('|')[0])  # Get the first option
        
        return risks
    
    def extract_all(self, text: str) -> Dict[str, Any]:
        """Extract all information from text"""
        return {
            "numbers": self.extract_numbers(text),
            "facilities": self.extract_facilities(text),
            "business_type": self.extract_business_type(text),
            "location": self.extract_location(text),
            "activity": self.extract_activity(text),
            "risks": self.extract_risks(text),
            "raw_text": text
        }
    
    def determine_user_type(self, text: str) -> UserType:
        """Determine user type from text"""
        text_lower = text.lower()
        
        business_indicators = ["business", "company", "hotel", "restaurant", "office", "store", "shop"]
        organization_indicators = ["school", "university", "hospital", "organization", "institution"]
        
        if any(indicator in text_lower for indicator in business_indicators):
            return UserType.BUSINESS
        elif any(indicator in text_lower for indicator in organization_indicators):
            return UserType.ORGANIZATION
        else:
            return UserType.INDIVIDUAL
    
    def determine_business_sector(self, text: str) -> Optional[BusinessSector]:
        """Determine business sector from text"""
        text_lower = text.lower()
        
        sector_mapping = {
            "hotel": BusinessSector.HOSPITALITY,
            "restaurant": BusinessSector.HOSPITALITY,
            "cafe": BusinessSector.HOSPITALITY,
            "bar": BusinessSector.HOSPITALITY,
            "school": BusinessSector.EDUCATION,
            "university": BusinessSector.EDUCATION,
            "college": BusinessSector.EDUCATION,
            "hospital": BusinessSector.HEALTHCARE,
            "clinic": BusinessSector.HEALTHCARE,
            "medical": BusinessSector.HEALTHCARE,
            "construction": BusinessSector.CONSTRUCTION,
            "building": BusinessSector.CONSTRUCTION,
            "factory": BusinessSector.MANUFACTURING,
            "warehouse": BusinessSector.MANUFACTURING,
            "plant": BusinessSector.MANUFACTURING,
            "office": BusinessSector.OFFICE,
            "store": BusinessSector.RETAIL,
            "shop": BusinessSector.RETAIL,
            "retail": BusinessSector.RETAIL,
            "gym": BusinessSector.SPORTS,
            "fitness": BusinessSector.SPORTS,
            "sports": BusinessSector.SPORTS,
            "ship": BusinessSector.MARITIME,
            "vessel": BusinessSector.MARITIME,
            "boat": BusinessSector.MARITIME,
        }
        
        for keyword, sector in sector_mapping.items():
            if keyword in text_lower:
                return sector
        
        return None
