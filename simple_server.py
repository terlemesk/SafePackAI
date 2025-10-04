#!/usr/bin/env python3
"""
Simplified SafePack AI server with core functionality
"""

import os
import sys
import json
import time
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from openai import OpenAI

# Load environment variables
load_dotenv()

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

# Import our modules
from perception.extractor import InformationExtractor
from perception.models import UserType, BusinessSector

# Initialize FastAPI app
app = FastAPI(
    title="SafePack AI - Simplified",
    description="Regulation-Aware Safety Recommendation Chatbot for FirstAidShop.gr",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
extractor = InformationExtractor()
openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Request/Response models
class RecommendationRequest(BaseModel):
    user_input: str
    include_cost_analysis: bool = True

class RecommendationResponse(BaseModel):
    success: bool
    message: str
    user_profile: dict
    recommendations: str
    processing_time: float

@app.get("/")
async def root():
    return {
        "message": "SafePack AI - Regulation-Aware Safety Recommendation Chatbot",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "openai_connected": bool(os.getenv("OPENAI_API_KEY")),
        "timestamp": time.time()
    }

@app.post("/recommend", response_model=RecommendationResponse)
async def get_recommendations(request: RecommendationRequest):
    """Get safety equipment recommendations"""
    start_time = time.time()
    
    try:
        # Step 1: Extract user information
        extracted_info = extractor.extract_all(request.user_input)
        
        # Step 2: Determine user type and business sector
        user_type = extractor.determine_user_type(request.user_input)
        business_sector = extractor.determine_business_sector(request.user_input)
        
        # Step 3: Create user profile
        user_profile = {
            "user_type": user_type.value,
            "business_sector": business_sector.value if business_sector else None,
            "business_type": extracted_info.get("business_type"),
            "room_count": extracted_info.get("numbers", {}).get("room_count"),
            "employee_count": extracted_info.get("numbers", {}).get("employee_count"),
            "facilities": extracted_info.get("facilities", []),
            "location": extracted_info.get("location"),
            "activity": extracted_info.get("activity")
        }
        
        # Step 4: Generate recommendations using OpenAI
        system_prompt = """
        You are SafePack AI, a specialized safety equipment recommendation assistant for FirstAidShop.gr, a Greek e-commerce platform for certified first aid kits and safety equipment.

        Your role is to provide accurate, legally-compliant safety equipment recommendations based on Greek and EU regulations.

        CRITICAL REQUIREMENTS:
        1. Always respond in formal Greek (Ελληνικά)
        2. Provide specific legal citations when possible (ΦΕΚ numbers, EU directives)
        3. Distinguish between mandatory requirements and recommendations
        4. Consider the specific context (hotel, office, individual use, etc.)
        5. Be practical and actionable
        6. ALWAYS provide complete responses - do not truncate or cut off mid-sentence
        7. Use proper HTML formatting for structure and readability

        FORMATTING REQUIREMENTS:
        - Use <h3> tags for main section headings
        - Use <h4> tags for subsection headings
        - Use <p> tags for paragraphs with proper spacing
        - Use <ul> and <li> tags for lists
        - Use <strong> tags for emphasis
        - Add proper line breaks between sections
        - Use <br><br> for paragraph spacing

        Structure your response with these exact sections:
        <h3>ΣΥΝΟΨΗ ΕΡΓΑΣΙΑΣ</h3>
        <h3>ΥΠΟΧΡΕΩΤΙΚΟΣ ΕΞΟΠΛΙΣΜΟΣ</h3>
        <h3>ΣΥΣΤΑΣΕΙΣ ΓΙΑ ΕΠΙΠΛΕΟΝ ΕΞΟΠΛΙΣΜΟ</h3>
        <h3>ΑΠΑΙΤΗΣΕΙΣ ΕΚΠΑΙΔΕΥΣΗΣ</h3>
        <h3>ΕΠΟΜΕΝΑ ΒΗΜΑΤΑ</h3>
        <h3>ΚΟΣΤΟΛΟΓΙΚΕΣ ΕΠΙΛΟΓΕΣ</h3>

        IMPORTANT: Complete your entire response with proper HTML formatting. Do not stop mid-sentence or leave sections incomplete.
        """
        
        user_prompt = f"""
        Based on the following user profile, provide safety equipment recommendations:

        USER INPUT: {request.user_input}
        
        EXTRACTED PROFILE:
        - User Type: {user_profile['user_type']}
        - Business Sector: {user_profile['business_sector']}
        - Business Type: {user_profile['business_type']}
        - Room Count: {user_profile['room_count']}
        - Employee Count: {user_profile['employee_count']}
        - Facilities: {user_profile['facilities']}
        - Location: {user_profile['location']}
        - Activity: {user_profile['activity']}

        Provide comprehensive safety equipment recommendations with legal justifications.
        """
        
        response = openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=3000,
            temperature=0.1
        )
        
        recommendations = response.choices[0].message.content
        processing_time = time.time() - start_time
        
        return RecommendationResponse(
            success=True,
            message="Συστάσεις ασφαλείας δημιουργήθηκαν επιτυχώς",
            user_profile=user_profile,
            recommendations=recommendations,
            processing_time=processing_time
        )
        
    except Exception as e:
        return RecommendationResponse(
            success=False,
            message=f"Σφάλμα κατά τη δημιουργία συστάσεων: {str(e)}",
            user_profile={},
            recommendations="",
            processing_time=time.time() - start_time
        )

@app.post("/chat")
async def chat(request: dict):
    """Simple chat endpoint"""
    message = request.get("message", "")
    
    if not message:
        raise HTTPException(status_code=400, detail="Message is required")
    
    try:
        # Use the recommendation endpoint for chat
        rec_request = RecommendationRequest(user_input=message)
        result = await get_recommendations(rec_request)
        
        return {
            "success": result.success,
            "response": result.recommendations,
            "user_profile": result.user_profile
        }
        
    except Exception as e:
        return {
            "success": False,
            "response": f"Λυπάμαι, προέκυψε σφάλμα: {str(e)}",
            "user_profile": {}
        }

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting SafePack AI - Simplified Server...")
    print("📋 Built for FirstAidShop.gr")
    print("🧠 Regulation-Aware Safety Recommendation Chatbot")
    print("-" * 50)
    
    uvicorn.run(
        "simple_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
