#!/usr/bin/env python3
"""
SafePack AI - Main FastAPI Application
Pure API service for FAS-Agents integration
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import JSONResponse
import uvicorn
import os
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="SafePack AI API",
    description="Safety regulation chatbot API for FAS-Agents integration",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware for FAS-Agents integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # Local development
        "http://localhost:5173",  # Vite dev server
        "https://your-fas-agents-domain.com",  # Production FAS-Agents
        "*"  # Allow all origins for development
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# API Key validation
def verify_api_key(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Verify API key for authentication"""
    api_key = os.getenv("SAFEPACK_API_KEY", "dev-key-123")
    
    if credentials.credentials != api_key:
        raise HTTPException(
            status_code=401,
            detail="Invalid API key"
        )
    
    return credentials.credentials

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "safepack-ai",
        "version": "1.0.0",
        "timestamp": "2024-01-01T00:00:00Z"
    }

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "SafePack AI API",
        "description": "Safety regulation chatbot API",
        "version": "1.0.0",
        "endpoints": {
            "chat": "/api/chat",
            "scraper": "/api/scraper", 
            "rag": "/api/rag",
            "health": "/health",
            "docs": "/docs"
        }
    }

# Import API routers
try:
    from .chatbot import router as chatbot_router
    from .scraper import router as scraper_router
    from .rag import router as rag_router
    
    # Include routers
    app.include_router(
        chatbot_router, 
        prefix="/api/chat", 
        tags=["chat"],
        dependencies=[Depends(verify_api_key)]
    )
    
    app.include_router(
        scraper_router, 
        prefix="/api/scraper", 
        tags=["scraper"],
        dependencies=[Depends(verify_api_key)]
    )
    
    app.include_router(
        rag_router, 
        prefix="/api/rag", 
        tags=["rag"],
        dependencies=[Depends(verify_api_key)]
    )
    
    logger.info("✅ All API routers loaded successfully")
    
except ImportError as e:
    logger.error(f"❌ Error importing API routers: {e}")
    
    # Create placeholder endpoints
    @app.get("/api/chat/")
    async def placeholder_chat():
        return {"message": "Chat API not available", "error": str(e)}
    
    @app.get("/api/scraper/")
    async def placeholder_scraper():
        return {"message": "Scraper API not available", "error": str(e)}
    
    @app.get("/api/rag/")
    async def placeholder_rag():
        return {"message": "RAG API not available", "error": str(e)}

# Error handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={"error": "Endpoint not found", "path": str(request.url)}
    )

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": str(exc)}
    )

# Startup event
@app.on_event("startup")
async def startup_event():
    """Startup event handler"""
    logger.info("🚀 SafePack AI API starting up...")
    logger.info("📡 CORS enabled for FAS-Agents integration")
    logger.info("🔐 API key authentication enabled")
    logger.info("✅ SafePack AI API ready!")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown event handler"""
    logger.info("🛑 SafePack AI API shutting down...")

if __name__ == "__main__":
    # Get configuration from environment
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    debug = os.getenv("DEBUG", "false").lower() == "true"
    
    logger.info(f"🌐 Starting server on {host}:{port}")
    logger.info(f"🐛 Debug mode: {debug}")
    
    uvicorn.run(
        "src.api.main:app",
        host=host,
        port=port,
        reload=debug,
        log_level="info"
    )