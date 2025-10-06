#!/usr/bin/env python3
"""
SafePack AI - Scraper API Endpoints
Document scraping functionality for FAS-Agents integration
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import asyncio
import time
import logging
from datetime import datetime
from pathlib import Path
import json

# Configure logging
logger = logging.getLogger(__name__)

# Initialize router
router = APIRouter()

# Pydantic models
class ScrapingRequest(BaseModel):
    """Scraping request model"""
    sources: List[str] = Field(default=["fek", "eur_lex"], description="Sources to scrape")
    max_docs_per_source: int = Field(default=10, description="Maximum documents per source")
    keywords: Optional[List[str]] = Field(None, description="Custom keywords to search")
    force_update: bool = Field(False, description="Force update even if recent data exists")

class ScrapingResponse(BaseModel):
    """Scraping response model"""
    success: bool = Field(..., description="Scraping success status")
    message: str = Field(..., description="Response message")
    documents_found: int = Field(..., description="Number of documents found")
    sources_scraped: List[str] = Field(..., description="Sources that were scraped")
    processing_time: float = Field(..., description="Processing time in seconds")
    timestamp: str = Field(..., description="Scraping timestamp")
    job_id: str = Field(..., description="Scraping job ID")

class ScrapingStatus(BaseModel):
    """Scraping status model"""
    job_id: str = Field(..., description="Job ID")
    status: str = Field(..., description="Job status")
    progress: float = Field(..., description="Progress percentage")
    documents_found: int = Field(..., description="Documents found so far")
    sources_completed: List[str] = Field(..., description="Completed sources")
    sources_remaining: List[str] = Field(..., description="Remaining sources")
    estimated_completion: Optional[str] = Field(None, description="Estimated completion time")
    error_message: Optional[str] = Field(None, description="Error message if failed")

class DocumentInfo(BaseModel):
    """Document information model"""
    id: str = Field(..., description="Document ID")
    title: str = Field(..., description="Document title")
    url: str = Field(..., description="Document URL")
    source: str = Field(..., description="Document source")
    scraped_at: str = Field(..., description="Scraping timestamp")
    content_length: int = Field(..., description="Content length in characters")
    metadata: Dict[str, Any] = Field(..., description="Document metadata")

# In-memory storage for scraping jobs (use database in production)
scraping_jobs: Dict[str, Dict[str, Any]] = {}

# Scraper logic (import from existing code)
try:
    from ...production_scraper import ProductionScraper
    SCRAPER_AVAILABLE = True
    logger.info("✅ Scraper logic imported successfully")
except ImportError:
    SCRAPER_AVAILABLE = False
    logger.warning("⚠️ Scraper logic not available, using placeholder")

async def run_scraping_job(job_id: str, sources: List[str], max_docs: int, keywords: Optional[List[str]] = None):
    """Run scraping job in background"""
    try:
        scraping_jobs[job_id]["status"] = "running"
        scraping_jobs[job_id]["started_at"] = datetime.now().isoformat()
        
        if SCRAPER_AVAILABLE:
            # Use existing scraper
            async with ProductionScraper() as scraper:
                documents = await scraper.scrape_all_sources(max_docs_per_source=max_docs)
                
                scraping_jobs[job_id]["status"] = "completed"
                scraping_jobs[job_id]["documents_found"] = len(documents)
                scraping_jobs[job_id]["completed_at"] = datetime.now().isoformat()
                scraping_jobs[job_id]["documents"] = [doc.to_dict() for doc in documents]
        else:
            # Placeholder scraping
            await asyncio.sleep(5)  # Simulate scraping time
            
            scraping_jobs[job_id]["status"] = "completed"
            scraping_jobs[job_id]["documents_found"] = 0
            scraping_jobs[job_id]["completed_at"] = datetime.now().isoformat()
            scraping_jobs[job_id]["documents"] = []
        
        logger.info(f"✅ Scraping job {job_id} completed")
    
    except Exception as e:
        scraping_jobs[job_id]["status"] = "failed"
        scraping_jobs[job_id]["error_message"] = str(e)
        scraping_jobs[job_id]["failed_at"] = datetime.now().isoformat()
        logger.error(f"❌ Scraping job {job_id} failed: {e}")

@router.post("/trigger", response_model=ScrapingResponse)
async def trigger_scraping(request: ScrapingRequest, background_tasks: BackgroundTasks):
    """
    Trigger document scraping
    
    Starts a background scraping job for the specified sources
    """
    try:
        # Generate job ID
        job_id = f"scraping_{int(time.time())}"
        
        # Initialize job
        scraping_jobs[job_id] = {
            "job_id": job_id,
            "status": "queued",
            "sources": request.sources,
            "max_docs_per_source": request.max_docs_per_source,
            "keywords": request.keywords,
            "created_at": datetime.now().isoformat(),
            "documents_found": 0,
            "sources_completed": [],
            "sources_remaining": request.sources.copy()
        }
        
        # Start background task
        background_tasks.add_task(
            run_scraping_job,
            job_id,
            request.sources,
            request.max_docs_per_source,
            request.keywords
        )
        
        logger.info(f"✅ Scraping job {job_id} queued")
        
        return ScrapingResponse(
            success=True,
            message=f"Scraping job {job_id} started",
            documents_found=0,
            sources_scraped=request.sources,
            processing_time=0.0,
            timestamp=datetime.now().isoformat(),
            job_id=job_id
        )
    
    except Exception as e:
        logger.error(f"❌ Error triggering scraping: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error starting scraping job: {str(e)}"
        )

@router.get("/status/{job_id}", response_model=ScrapingStatus)
async def get_scraping_status(job_id: str):
    """
    Get scraping job status
    
    Returns the current status of a scraping job
    """
    try:
        if job_id not in scraping_jobs:
            raise HTTPException(
                status_code=404,
                detail=f"Scraping job {job_id} not found"
            )
        
        job = scraping_jobs[job_id]
        
        # Calculate progress
        total_sources = len(job["sources"])
        completed_sources = len(job["sources_completed"])
        progress = (completed_sources / total_sources) * 100 if total_sources > 0 else 0
        
        return ScrapingStatus(
            job_id=job_id,
            status=job["status"],
            progress=progress,
            documents_found=job["documents_found"],
            sources_completed=job["sources_completed"],
            sources_remaining=job["sources_remaining"],
            estimated_completion=None,  # Could calculate based on progress
            error_message=job.get("error_message")
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error getting scraping status: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving scraping status: {str(e)}"
        )

@router.get("/jobs")
async def list_scraping_jobs():
    """
    List all scraping jobs
    
    Returns a list of all scraping jobs with their status
    """
    try:
        jobs = []
        for job_id, job_data in scraping_jobs.items():
            jobs.append({
                "job_id": job_id,
                "status": job_data["status"],
                "created_at": job_data["created_at"],
                "documents_found": job_data["documents_found"],
                "sources": job_data["sources"]
            })
        
        return {
            "jobs": jobs,
            "total_jobs": len(jobs),
            "timestamp": datetime.now().isoformat()
        }
    
    except Exception as e:
        logger.error(f"❌ Error listing scraping jobs: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error listing scraping jobs: {str(e)}"
        )

@router.get("/documents/{job_id}")
async def get_scraped_documents(job_id: str, limit: int = 50, offset: int = 0):
    """
    Get scraped documents from a job
    
    Returns the documents found by a specific scraping job
    """
    try:
        if job_id not in scraping_jobs:
            raise HTTPException(
                status_code=404,
                detail=f"Scraping job {job_id} not found"
            )
        
        job = scraping_jobs[job_id]
        
        if job["status"] != "completed":
            raise HTTPException(
                status_code=400,
                detail=f"Job {job_id} is not completed yet"
            )
        
        documents = job.get("documents", [])
        
        # Apply pagination
        start_idx = offset
        end_idx = offset + limit
        paginated_docs = documents[start_idx:end_idx]
        
        return {
            "job_id": job_id,
            "documents": paginated_docs,
            "total_documents": len(documents),
            "limit": limit,
            "offset": offset,
            "has_more": end_idx < len(documents)
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error getting scraped documents: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving scraped documents: {str(e)}"
        )

@router.delete("/job/{job_id}")
async def delete_scraping_job(job_id: str):
    """
    Delete a scraping job
    
    Removes a scraping job and its data
    """
    try:
        if job_id not in scraping_jobs:
            raise HTTPException(
                status_code=404,
                detail=f"Scraping job {job_id} not found"
            )
        
        del scraping_jobs[job_id]
        logger.info(f"✅ Scraping job {job_id} deleted")
        
        return {"message": f"Scraping job {job_id} deleted successfully"}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error deleting scraping job: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error deleting scraping job: {str(e)}"
        )

@router.get("/sources")
async def get_available_sources():
    """
    Get available scraping sources
    
    Returns list of available sources for scraping
    """
    try:
        sources = [
            {
                "id": "fek",
                "name": "ΦΕΚ (Greek Government Gazette)",
                "description": "Greek government regulations and laws",
                "language": "el",
                "status": "available"
            },
            {
                "id": "eur_lex",
                "name": "EUR-Lex (EU Directives)",
                "description": "European Union directives and regulations",
                "language": "en",
                "status": "available"
            },
            {
                "id": "ministry_health",
                "name": "Ministry of Health",
                "description": "Greek Ministry of Health guidance",
                "language": "el",
                "status": "available"
            },
            {
                "id": "ministry_labor",
                "name": "Ministry of Labor",
                "description": "Greek Ministry of Labor regulations",
                "language": "el",
                "status": "available"
            }
        ]
        
        return {
            "sources": sources,
            "total_sources": len(sources),
            "timestamp": datetime.now().isoformat()
        }
    
    except Exception as e:
        logger.error(f"❌ Error getting available sources: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving available sources: {str(e)}"
        )

@router.post("/test")
async def test_scraping():
    """
    Test scraping functionality
    
    Runs a simple test scraping job
    """
    try:
        test_sources = ["fek"]
        test_max_docs = 2
        
        # Create test job
        job_id = f"test_{int(time.time())}"
        scraping_jobs[job_id] = {
            "job_id": job_id,
            "status": "running",
            "sources": test_sources,
            "max_docs_per_source": test_max_docs,
            "created_at": datetime.now().isoformat(),
            "documents_found": 0,
            "sources_completed": [],
            "sources_remaining": test_sources.copy()
        }
        
        # Run test scraping
        await run_scraping_job(job_id, test_sources, test_max_docs)
        
        return {
            "test_job_id": job_id,
            "sources_tested": test_sources,
            "max_docs": test_max_docs,
            "status": scraping_jobs[job_id]["status"],
            "documents_found": scraping_jobs[job_id]["documents_found"],
            "timestamp": datetime.now().isoformat()
        }
    
    except Exception as e:
        logger.error(f"❌ Scraping test error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Scraping test failed: {str(e)}"
        )
