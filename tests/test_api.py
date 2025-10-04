"""
Test cases for the API endpoints
"""

import pytest
from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)


class TestAPIEndpoints:
    """Test cases for API endpoints"""
    
    def test_root_endpoint(self):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "SafePack AI" in data["message"]
    
    def test_health_endpoint(self):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "version" in data
        assert "services" in data
    
    def test_recommendation_endpoint_structure(self):
        """Test recommendation endpoint structure (without OpenAI key)"""
        # This test would require OpenAI API key to work fully
        # We're testing the endpoint structure and error handling
        
        request_data = {
            "user_input": "I run a hotel with 25 rooms and a pool",
            "include_cost_analysis": True,
            "include_product_suggestions": True
        }
        
        response = client.post("/recommend", json=request_data)
        
        # Should return 200 even if OpenAI fails (graceful error handling)
        assert response.status_code == 200
        data = response.json()
        
        # Check response structure
        assert "success" in data
        assert "message" in data
        assert "compliance_level" in data
        assert "compliance_score" in data
        assert "processing_time" in data
    
    def test_chat_endpoint_structure(self):
        """Test chat endpoint structure"""
        request_data = {
            "message": "What safety equipment do I need for my hotel?",
            "conversation_id": "test123"
        }
        
        response = client.post("/chat", json=request_data)
        assert response.status_code == 200
        data = response.json()
        
        # Check response structure
        assert "success" in data
        assert "message" in data
        assert "response" in data
        assert "conversation_id" in data
        assert "timestamp" in data
    
    def test_search_endpoint_structure(self):
        """Test search endpoint structure"""
        request_data = {
            "query": "hotel safety requirements",
            "max_results": 5,
            "min_score": 0.5
        }
        
        response = client.post("/search", json=request_data)
        assert response.status_code == 200
        data = response.json()
        
        # Check response structure
        assert "success" in data
        assert "message" in data
        assert "results" in data
        assert "total_results" in data
        assert "processing_time" in data
    
    def test_stats_endpoint(self):
        """Test statistics endpoint"""
        response = client.get("/stats")
        assert response.status_code == 200
        data = response.json()
        
        # Check response structure
        assert "vector_store" in data
        assert "services" in data


class TestRequestValidation:
    """Test request validation"""
    
    def test_recommendation_request_validation(self):
        """Test recommendation request validation"""
        # Valid request
        valid_request = {
            "user_input": "I need safety equipment for my office"
        }
        response = client.post("/recommend", json=valid_request)
        assert response.status_code == 200
        
        # Invalid request (missing required field)
        invalid_request = {}
        response = client.post("/recommend", json=invalid_request)
        assert response.status_code == 422  # Validation error
    
    def test_chat_request_validation(self):
        """Test chat request validation"""
        # Valid request
        valid_request = {
            "message": "Hello, I need help with safety equipment"
        }
        response = client.post("/chat", json=valid_request)
        assert response.status_code == 200
        
        # Invalid request (missing required field)
        invalid_request = {}
        response = client.post("/chat", json=invalid_request)
        assert response.status_code == 422  # Validation error
    
    def test_search_request_validation(self):
        """Test search request validation"""
        # Valid request
        valid_request = {
            "query": "safety equipment"
        }
        response = client.post("/search", json=valid_request)
        assert response.status_code == 200
        
        # Invalid request (missing required field)
        invalid_request = {}
        response = client.post("/search", json=invalid_request)
        assert response.status_code == 422  # Validation error


class TestErrorHandling:
    """Test error handling"""
    
    def test_invalid_endpoint(self):
        """Test invalid endpoint"""
        response = client.get("/invalid-endpoint")
        assert response.status_code == 404
    
    def test_method_not_allowed(self):
        """Test method not allowed"""
        response = client.get("/recommend")
        assert response.status_code == 405  # Method not allowed
    
    def test_malformed_json(self):
        """Test malformed JSON"""
        response = client.post(
            "/recommend",
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422


if __name__ == "__main__":
    pytest.main([__file__])
