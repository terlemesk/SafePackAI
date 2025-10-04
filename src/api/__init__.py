"""
FastAPI Backend - REST API for SafePack AI
"""

from .main import app
from .models import RecommendationRequest, RecommendationResponse, ChatRequest, ChatResponse

__all__ = ["app", "RecommendationRequest", "RecommendationResponse", "ChatRequest", "ChatResponse"]
