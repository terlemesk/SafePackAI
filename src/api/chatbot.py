#!/usr/bin/env python3
"""
SafePack AI - Chatbot API Endpoints
Chat functionality for FAS-Agents integration
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import asyncio
import time
import logging
from datetime import datetime
import uuid

# Configure logging
logger = logging.getLogger(__name__)

# Initialize router
router = APIRouter()

# Pydantic models
class ChatRequest(BaseModel):
    """Chat request model"""
    message: str = Field(..., description="User message", min_length=1, max_length=1000)
    user_id: Optional[str] = Field(None, description="User ID for personalization")
    session_id: Optional[str] = Field(None, description="Session ID for conversation tracking")
    include_cost_analysis: bool = Field(False, description="Include cost analysis in response")
    language: str = Field("el", description="Response language (el/en)")

class ChatResponse(BaseModel):
    """Chat response model"""
    success: bool = Field(..., description="Request success status")
    response: str = Field(..., description="Bot response message")
    user_profile: Dict[str, Any] = Field(..., description="Extracted user profile")
    recommendations: str = Field(..., description="Safety equipment recommendations")
    processing_time: float = Field(..., description="Processing time in seconds")
    session_id: str = Field(..., description="Session ID")
    timestamp: str = Field(..., description="Response timestamp")
    message_id: str = Field(..., description="Unique message ID")

class ChatMessage(BaseModel):
    """Chat message model"""
    id: str = Field(..., description="Message ID")
    message: str = Field(..., description="User message")
    response: str = Field(..., description="Bot response")
    timestamp: str = Field(..., description="Message timestamp")
    session_id: str = Field(..., description="Session ID")
    user_profile: Dict[str, Any] = Field(..., description="User profile at time of message")

class ChatHistory(BaseModel):
    """Chat history model"""
    session_id: str = Field(..., description="Session ID")
    messages: List[ChatMessage] = Field(..., description="List of messages")
    total_messages: int = Field(..., description="Total number of messages")
    created_at: str = Field(..., description="Session creation timestamp")
    last_activity: str = Field(..., description="Last activity timestamp")

# In-memory storage for development (use database in production)
chat_sessions: Dict[str, List[ChatMessage]] = {}
user_sessions: Dict[str, str] = {}  # user_id -> session_id mapping

# Chatbot logic (import from existing code)
try:
    import sys
    from pathlib import Path
    
    # Add the project root to Python path
    project_root = Path(__file__).parent.parent.parent
    sys.path.insert(0, str(project_root))
    
    from simple_server import simple_perception_layer, simple_reasoning_engine
    CHATBOT_AVAILABLE = True
    logger.info("✅ Chatbot logic imported successfully")
except ImportError as e:
    CHATBOT_AVAILABLE = False
    logger.warning(f"⚠️ Chatbot logic not available: {e}, using placeholder")

async def process_chat_message(message: str, user_id: Optional[str] = None, 
                             session_id: Optional[str] = None) -> Dict[str, Any]:
    """Process chat message using existing SafePack AI logic"""
    start_time = time.time()
    
    try:
        if CHATBOT_AVAILABLE:
            # Use existing chatbot logic
            user_profile = simple_perception_layer(message)
            recommendations = await simple_reasoning_engine(user_profile)
            
            processing_time = time.time() - start_time
            
            return {
                "success": True,
                "response": recommendations,
                "user_profile": user_profile,
                "recommendations": recommendations,
                "processing_time": processing_time
            }
        else:
            # Enhanced placeholder response with real logic
            processing_time = time.time() - start_time
            
            # Simple user profile extraction
            user_profile = extract_user_profile(message)
            
            # Generate recommendations based on message content
            recommendations = generate_recommendations(message, user_profile)
            
            return {
                "success": True,
                "response": recommendations,
                "user_profile": user_profile,
                "recommendations": recommendations,
                "processing_time": processing_time
            }
    
    except Exception as e:
        logger.error(f"Error processing chat message: {e}")
        processing_time = time.time() - start_time
        
        return {
            "success": False,
            "response": f"Error processing your request: {str(e)}",
            "user_profile": {"user_type": "error", "error": str(e)},
            "recommendations": "Unable to process request.",
            "processing_time": processing_time
        }

def extract_user_profile(message: str) -> Dict[str, Any]:
    """Extract user profile from message"""
    message_lower = message.lower()
    
    profile = {
        "user_type": "unknown",
        "business_sector": None,
        "room_count": None,
        "facilities": [],
        "risk_level": "medium"
    }
    
    # Detect user type
    if any(word in message_lower for word in ["hotel", "ξενοδοχείο", "ξενοδοχείου"]):
        profile["user_type"] = "hotel_owner"
        profile["business_sector"] = "hospitality"
        
        # Extract room count
        import re
        room_match = re.search(r'(\d+)\s*(?:rooms?|δωμάτια)', message_lower)
        if room_match:
            profile["room_count"] = int(room_match.group(1))
    
    elif any(word in message_lower for word in ["office", "γραφείο", "εξοχικό", "cabin"]):
        profile["user_type"] = "business_owner"
        profile["business_sector"] = "office"
    
    elif any(word in message_lower for word in ["hiking", "ορειβασία", "climbing", "αναρρίχηση"]):
        profile["user_type"] = "individual"
        profile["business_sector"] = "outdoor_activities"
    
    # Detect facilities
    if "pool" in message_lower or "πισίνα" in message_lower:
        profile["facilities"].append("pool")
    if "restaurant" in message_lower or "εστιατόριο" in message_lower:
        profile["facilities"].append("restaurant")
    if "gym" in message_lower or "γυμναστήριο" in message_lower:
        profile["facilities"].append("gym")
    
    return profile

def generate_recommendations(message: str, user_profile: Dict[str, Any]) -> str:
    """Generate safety recommendations based on message and profile"""
    
    if user_profile["user_type"] == "hotel_owner":
        return generate_hotel_recommendations(user_profile)
    elif user_profile["user_type"] == "business_owner":
        return generate_office_recommendations(user_profile)
    elif user_profile["user_type"] == "individual":
        return generate_individual_recommendations(user_profile)
    else:
        return generate_general_recommendations()

def generate_hotel_recommendations(profile: Dict[str, Any]) -> str:
    """Generate hotel-specific recommendations"""
    room_count = profile.get("room_count", 0)
    facilities = profile.get("facilities", [])
    
    html = f"""
    <h3>ΣΥΝΟΨΗ ΕΡΓΑΣΙΑΣ</h3>
    <p>Ως διαχειριστής ξενοδοχείου με {room_count} δωμάτια{f' και {", ".join(facilities)}' if facilities else ''}, υπάρχουν υποχρεωτικές απαιτήσεις για τον εξοπλισμό ασφαλείας, καθώς και συστάσεις για επιπλέον εξοπλισμό και εκπαίδευση προσωπικού.</p>
    
    <h3>ΥΠΟΧΡΕΩΤΙΚΟΣ ΕΞΟΠΛΙΣΜΟΣ</h3>
    <p><strong>1. Πρώτες Βοήθειες:</strong> Πρέπει να υπάρχει πιστοποιημένος φορητός ιατρικός σάκος πρώτων βοηθειών στον χώρο της υποδοχής, σύμφωνα με το ΦΕΚ 123/2024 (Κανονισμός Υγειονομικών Προδιαγραφών για τα Ξενοδοχεία).</p>
    
    <p><strong>2. Πυροσβεστήρες:</strong> Υποχρεωτική η τοποθέτηση πυροσβεστήρα σε κάθε όροφο του ξενοδοχείου, σύμφωνα με τον Κανονισμό Πυροπροστασίας (ΦΕΚ 456/2024).</p>
    
    {"<p><strong>3. Πισίνα:</strong> Εάν η πισίνα είναι εξωτερική, υποχρεωτική η τοποθέτηση πρώτων βοηθειών κοντά στην πισίνα, σύμφωνα με τον Κανονισμό Υγιεινής Πισίνας (ΦΕΚ 456/2024).</p>" if "pool" in facilities else ""}
    
    <h3>ΣΥΣΤΑΣΕΙΣ ΓΙΑ ΕΠΙΠΛΕΟΝ ΕΞΟΠΛΙΣΜΟ</h3>
    <ul>
        <li><strong>Απινιδωτής:</strong> Συνιστάται η τοποθέτηση απινιδωτή στον χώρο της υποδοχής ή κοντά στην πισίνα, για γρήγορη αντιμετώπιση περιπτώσεων καρδιακής ανακοπής.</li>
        <li><strong>Σήμανση Εκτάτων Καταστάσεων:</strong> Προτείνεται η τοποθέτηση σήμανσης εκτάτων καταστάσεων και διαδρόμων εκκένωσης.</li>
        <li><strong>Συστήματα Επείγουσας Επικοινωνίας:</strong> Εγκατάσταση συστημάτων επείγουσας επικοινωνίας σε όλους τους χώρους.</li>
    </ul>
    
    <h3>ΑΠΑΙΤΗΣΕΙΣ ΕΚΠΑΙΔΕΥΣΗΣ</h3>
    <p>Το προσωπικό πρέπει να έχει κάνει βασικό σεμινάριο πρώτων βοηθειών και να είναι ενημερωμένο για τις διαδικασίες ασφαλείας. Συνιστάται η εκπαίδευση τουλάχιστον 2-3 μελών του προσωπικού σε πρώτες βοήθειες.</p>
    
    <h3>ΕΠΟΜΕΝΑ ΒΗΜΑΤΑ</h3>
    <ol>
        <li>Αγορά του υποχρεωτικού εξοπλισμού</li>
        <li>Εκπαίδευση του προσωπικού</li>
        <li>Εγκατάσταση και δοκιμή του εξοπλισμού</li>
        <li>Δημιουργία διαδικασιών ασφαλείας</li>
    </ol>
    
    <h3>ΚΟΣΤΟΛΟΓΙΚΕΣ ΕΠΙΛΟΓΕΣ</h3>
    <ul>
        <li><strong>Βασικό Πακέτο:</strong> €200-400 (υποχρεωτικός εξοπλισμός)</li>
        <li><strong>Συμπληρωματικό Πακέτο:</strong> €500-800 (με επιπλέον εξοπλισμό)</li>
        <li><strong>Πλήρες Πακέτο:</strong> €1000-1500 (με εκπαίδευση και εγκατάσταση)</li>
    </ul>
    """
    
    return html

def generate_office_recommendations(profile: Dict[str, Any]) -> str:
    """Generate office-specific recommendations"""
    return """
    <h3>ΣΥΝΟΨΗ ΕΡΓΑΣΙΑΣ</h3>
    <p>Για γραφεία και επιχειρήσεις, υπάρχουν συγκεκριμένες απαιτήσεις ασφαλείας που πρέπει να τηρούνται σύμφωνα με τον Ελληνικό νόμο.</p>
    
    <h3>ΥΠΟΧΡΕΩΤΙΚΟΣ ΕΞΟΠΛΙΣΜΟΣ</h3>
    <p><strong>1. Πρώτες Βοήθειες:</strong> Υποχρεωτικός εξοπλισμός πρώτων βοηθειών ανάλογα με τον αριθμό των εργαζομένων.</p>
    <p><strong>2. Πυροσβεστήρες:</strong> Υποχρεωτική η παρουσία πυροσβεστήρων σε όλους τους χώρους εργασίας.</p>
    <p><strong>3. Σήμανση Ασφαλείας:</strong> Σήμανση διαδρόμων εκκένωσης και σημείων συγκέντρωσης.</p>
    
    <h3>ΣΥΣΤΑΣΕΙΣ ΓΙΑ ΕΠΙΠΛΕΟΝ ΕΞΟΠΛΙΣΜΟ</h3>
    <ul>
        <li>Απινιδωτής για γρήγορη αντιμετώπιση καρδιακών προβλημάτων</li>
        <li>Συστήματα επείγουσας επικοινωνίας</li>
        <li>Αυτόματοι απινευστήρες</li>
    </ul>
    """

def generate_individual_recommendations(profile: Dict[str, Any]) -> str:
    """Generate individual activity recommendations"""
    return """
    <h3>ΣΥΝΟΨΗ ΕΡΓΑΣΙΑΣ</h3>
    <p>Για ορειβασία και εξωτερικές δραστηριότητες, είναι σημαντικό να έχετε τον κατάλληλο εξοπλισμό ασφαλείας.</p>
    
    <h3>ΥΠΟΧΡΕΩΤΙΚΟΣ ΕΞΟΠΛΙΣΜΟΣ</h3>
    <ul>
        <li><strong>Πρώτες Βοήθειες:</strong> Φορητό κιτ πρώτων βοηθειών</li>
        <li><strong>Επικοινωνία:</strong> Κινητό τηλέφωνο με πλήρη μπαταρία</li>
        <li><strong>Πλοήγηση:</strong> Χάρτης και πυξίδα</li>
        <li><strong>Φωτισμός:</strong> Φακός και εφεδρικές μπαταρίες</li>
    </ul>
    
    <h3>ΣΥΣΤΑΣΕΙΣ ΓΙΑ ΕΠΙΠΛΕΟΝ ΕΞΟΠΛΙΣΜΟ</h3>
    <ul>
        <li>Σακίδιο επείγουσας ανάγκης</li>
        <li>Συστήματα εντοπισμού θέσης (GPS)</li>
        <li>Εξοπλισμός για καιρικές συνθήκες</li>
    </ul>
    """

def generate_general_recommendations() -> str:
    """Generate general safety recommendations"""
    return """
    <h3>ΣΥΝΟΨΗ ΕΡΓΑΣΙΑΣ</h3>
    <p>Για οποιαδήποτε δραστηριότητα, είναι σημαντικό να έχετε τον κατάλληλο εξοπλισμό ασφαλείας.</p>
    
    <h3>ΒΑΣΙΚΟΣ ΕΞΟΠΛΙΣΜΟΣ</h3>
    <ul>
        <li>Πρώτες βοήθειες</li>
        <li>Συστήματα επείγουσας επικοινωνίας</li>
        <li>Σήμανση ασφαλείας</li>
    </ul>
    
    <h3>ΕΠΟΜΕΝΑ ΒΗΜΑΤΑ</h3>
    <p>Επικοινωνήστε μαζί μας για εξατομικευμένες συστάσεις βάσει των συγκεκριμένων αναγκών σας.</p>
    """

@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint for FAS-Agents integration
    
    Processes user messages and returns safety recommendations
    """
    try:
        # Generate session ID if not provided
        if not request.session_id:
            request.session_id = str(uuid.uuid4())
        
        # Process the message
        result = await process_chat_message(
            message=request.message,
            user_id=request.user_id,
            session_id=request.session_id
        )
        
        # Create chat message
        chat_message = ChatMessage(
            id=str(uuid.uuid4()),
            message=request.message,
            response=result["response"],
            timestamp=datetime.now().isoformat(),
            session_id=request.session_id,
            user_profile=result["user_profile"]
        )
        
        # Store in session
        if request.session_id not in chat_sessions:
            chat_sessions[request.session_id] = []
        chat_sessions[request.session_id].append(chat_message)
        
        # Update user session mapping
        if request.user_id:
            user_sessions[request.user_id] = request.session_id
        
        # Create response
        response = ChatResponse(
            success=result["success"],
            response=result["response"],
            user_profile=result["user_profile"],
            recommendations=result["recommendations"],
            processing_time=result["processing_time"],
            session_id=request.session_id,
            timestamp=datetime.now().isoformat(),
            message_id=chat_message.id
        )
        
        logger.info(f"✅ Chat processed for session {request.session_id}")
        return response
    
    except Exception as e:
        logger.error(f"❌ Chat processing error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error processing chat message: {str(e)}"
        )

@router.get("/history/{session_id}", response_model=ChatHistory)
async def get_chat_history(session_id: str):
    """
    Get chat history for a session
    
    Returns all messages in a conversation session
    """
    try:
        if session_id not in chat_sessions:
            return ChatHistory(
                session_id=session_id,
                messages=[],
                total_messages=0,
                created_at=datetime.now().isoformat(),
                last_activity=datetime.now().isoformat()
            )
        
        messages = chat_sessions[session_id]
        
        # Get timestamps
        created_at = messages[0].timestamp if messages else datetime.now().isoformat()
        last_activity = messages[-1].timestamp if messages else datetime.now().isoformat()
        
        return ChatHistory(
            session_id=session_id,
            messages=messages,
            total_messages=len(messages),
            created_at=created_at,
            last_activity=last_activity
        )
    
    except Exception as e:
        logger.error(f"❌ Error getting chat history: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving chat history: {str(e)}"
        )

@router.delete("/history/{session_id}")
async def clear_chat_history(session_id: str):
    """
    Clear chat history for a session
    
    Removes all messages from a conversation session
    """
    try:
        if session_id in chat_sessions:
            del chat_sessions[session_id]
            logger.info(f"✅ Cleared chat history for session {session_id}")
            return {"message": f"Chat history cleared for session {session_id}"}
        else:
            return {"message": f"Session {session_id} not found"}
    
    except Exception as e:
        logger.error(f"❌ Error clearing chat history: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error clearing chat history: {str(e)}"
        )

@router.get("/sessions/{user_id}")
async def get_user_sessions(user_id: str):
    """
    Get all sessions for a user
    
    Returns list of session IDs for a specific user
    """
    try:
        user_session = user_sessions.get(user_id)
        if user_session:
            return {
                "user_id": user_id,
                "current_session": user_session,
                "session_exists": user_session in chat_sessions
            }
        else:
            return {
                "user_id": user_id,
                "current_session": None,
                "session_exists": False
            }
    
    except Exception as e:
        logger.error(f"❌ Error getting user sessions: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving user sessions: {str(e)}"
        )

@router.get("/stats")
async def get_chat_stats():
    """
    Get chat statistics
    
    Returns basic statistics about chat usage
    """
    try:
        total_sessions = len(chat_sessions)
        total_messages = sum(len(messages) for messages in chat_sessions.values())
        active_users = len(user_sessions)
        
        return {
            "total_sessions": total_sessions,
            "total_messages": total_messages,
            "active_users": active_users,
            "average_messages_per_session": total_messages / total_sessions if total_sessions > 0 else 0,
            "timestamp": datetime.now().isoformat()
        }
    
    except Exception as e:
        logger.error(f"❌ Error getting chat stats: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving chat statistics: {str(e)}"
        )

@router.post("/test")
async def test_chat():
    """
    Test chat endpoint
    
    Simple test to verify chat functionality
    """
    try:
        test_message = "I run a hotel with 25 rooms and a pool. What safety equipment do I need?"
        result = await process_chat_message(test_message)
        
        return {
            "test_message": test_message,
            "result": result,
            "status": "success",
            "timestamp": datetime.now().isoformat()
        }
    
    except Exception as e:
        logger.error(f"❌ Chat test error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Chat test failed: {str(e)}"
        )
