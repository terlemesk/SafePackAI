"""
Test cases for the perception layer
"""

import pytest
from src.perception import UserClassifier, InformationExtractor
from src.perception.models import UserType, BusinessSector, RiskType


class TestUserClassifier:
    """Test cases for UserClassifier"""
    
    def test_individual_user_classification(self):
        """Test classification of individual users"""
        # This would require OpenAI API key in real testing
        # For now, we'll test the extractor component
        extractor = InformationExtractor()
        
        # Test hiking scenario
        result = extractor.extract_all("I'm going hiking to Mount Olympus this weekend")
        
        assert result["activity"] == "hiking"
        assert "olympus" in result["raw_text"].lower()
    
    def test_business_user_classification(self):
        """Test classification of business users"""
        extractor = InformationExtractor()
        
        # Test hotel scenario
        result = extractor.extract_all("I run a hotel with 25 rooms and a pool in Rhodes")
        
        assert result["business_type"] == "hotel"
        assert result["numbers"]["room_count"] == 25
        assert "pool" in result["facilities"]
        assert result["location"] == "Rhodes"
    
    def test_risk_extraction(self):
        """Test risk extraction from user input"""
        extractor = InformationExtractor()
        
        # Test pool-related risks
        result = extractor.extract_all("I have a hotel with a pool and restaurant")
        
        assert "pool" in result["facilities"]
        assert "restaurant" in result["facilities"]
    
    def test_user_type_determination(self):
        """Test user type determination"""
        extractor = InformationExtractor()
        
        # Individual
        user_type = extractor.determine_user_type("I need first aid kit for hiking")
        assert user_type == UserType.INDIVIDUAL
        
        # Business
        user_type = extractor.determine_user_type("I run a hotel business")
        assert user_type == UserType.BUSINESS
        
        # Organization
        user_type = extractor.determine_user_type("I work at a school")
        assert user_type == UserType.ORGANIZATION
    
    def test_business_sector_determination(self):
        """Test business sector determination"""
        extractor = InformationExtractor()
        
        # Hospitality
        sector = extractor.determine_business_sector("I have a hotel")
        assert sector == BusinessSector.HOSPITALITY
        
        # Education
        sector = extractor.determine_business_sector("I work at a school")
        assert sector == BusinessSector.EDUCATION
        
        # Healthcare
        sector = extractor.determine_business_sector("I work at a hospital")
        assert sector == BusinessSector.HEALTHCARE


class TestInformationExtractor:
    """Test cases for InformationExtractor"""
    
    def test_number_extraction(self):
        """Test extraction of numbers from text"""
        extractor = InformationExtractor()
        
        # Test room count
        result = extractor.extract_numbers("I have a hotel with 30 rooms")
        assert result["room_count"] == 30
        
        # Test employee count
        result = extractor.extract_numbers("We have 15 employees")
        assert result["employee_count"] == 15
    
    def test_facility_extraction(self):
        """Test extraction of facilities"""
        extractor = InformationExtractor()
        
        result = extractor.extract_facilities("I have a hotel with pool, restaurant and gym")
        
        assert "pool" in result
        assert "restaurant" in result
        assert "gym" in result
    
    def test_location_extraction(self):
        """Test extraction of locations"""
        extractor = InformationExtractor()
        
        # Test Greek cities
        result = extractor.extract_location("I'm in Athens")
        assert result == "Athens"
        
        result = extractor.extract_location("My hotel is in Thessaloniki")
        assert result == "Thessaloniki"
    
    def test_risk_extraction(self):
        """Test extraction of risk-related keywords"""
        extractor = InformationExtractor()
        
        result = extractor.extract_risks("I need equipment for burns, cuts and drowning")
        
        assert "burns" in result
        assert "cuts" in result
        assert "drowning" in result


if __name__ == "__main__":
    pytest.main([__file__])
