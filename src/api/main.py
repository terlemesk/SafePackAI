"""
FastAPI main application for SafePack AI
"""

import os
import time
from typing import Dict, Any, List
from fastapi import FastAPI, HTTPException, UploadFile, File, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import uvicorn

from .models import (
    RecommendationRequest, RecommendationResponse, ChatRequest, ChatResponse,
    HealthResponse, DocumentUploadRequest, DocumentUploadResponse,
    SearchRequest, SearchResponse, SearchResultResponse
)
from ..perception import UserClassifier
from ..rag import DocumentProcessor, VectorStore, DocumentRetriever
from ..reasoning import ComplianceEngine, RecommendationGenerator
from ..utils.config import Settings


# Global variables for services
classifier: UserClassifier = None
vector_store: VectorStore = None
document_processor: DocumentProcessor = None
document_retriever: DocumentRetriever = None
compliance_engine: ComplianceEngine = None
recommendation_generator: RecommendationGenerator = None
settings: Settings = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    global classifier, vector_store, document_processor, document_retriever
    global compliance_engine, recommendation_generator, settings
    
    # Startup
    print("🚀 Starting SafePack AI...")
    
    # Load settings
    settings = Settings()
    
    # Initialize services
    try:
        # Initialize classifier
        classifier = UserClassifier(settings.openai_api_key, settings.openai_model)
        print("✅ User classifier initialized")
        
        # Initialize vector store
        vector_store = VectorStore(settings.chroma_persist_directory)
        print("✅ Vector store initialized")
        
        # Initialize document processor
        document_processor = DocumentProcessor()
        print("✅ Document processor initialized")
        
        # Initialize document retriever
        document_retriever = DocumentRetriever(vector_store)
        print("✅ Document retriever initialized")
        
        # Initialize compliance engine
        compliance_engine = ComplianceEngine(settings.openai_api_key, settings.openai_model)
        print("✅ Compliance engine initialized")
        
        # Initialize recommendation generator
        recommendation_generator = RecommendationGenerator(settings.openai_api_key, settings.openai_model)
        print("✅ Recommendation generator initialized")
        
        print("🎉 SafePack AI is ready!")
        
    except Exception as e:
        print(f"❌ Error initializing services: {e}")
        raise
    
    yield
    
    # Shutdown
    print("🛑 Shutting down SafePack AI...")


# Create FastAPI app
app = FastAPI(
    title="SafePack AI",
    description="Regulation-Aware Safety Recommendation Chatbot for FirstAidShop.gr",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint"""
    return {
        "message": "SafePack AI - Regulation-Aware Safety Recommendation Chatbot",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    services_status = {}
    
    try:
        # Check OpenAI connection
        if classifier:
            services_status["openai"] = "connected"
        else:
            services_status["openai"] = "disconnected"
        
        # Check vector store
        if vector_store:
            stats = vector_store.get_collection_stats()
            services_status["vector_store"] = f"connected ({stats.get('total_documents', 0)} documents)"
        else:
            services_status["vector_store"] = "disconnected"
        
        # Check other services
        services_status["document_processor"] = "ready" if document_processor else "not_ready"
        services_status["compliance_engine"] = "ready" if compliance_engine else "not_ready"
        
    except Exception as e:
        services_status["error"] = str(e)
    
    return HealthResponse(
        status="healthy" if all("disconnected" not in status for status in services_status.values()) else "degraded",
        version="1.0.0",
        services=services_status
    )


@app.post("/recommend", response_model=RecommendationResponse)
async def get_safety_recommendations(request: RecommendationRequest):
    """
    Get safety equipment recommendations based on user input
    """
    start_time = time.time()
    
    try:
        # Step 1: Classify user
        classification_result = classifier.classify_user(request.user_input)
        user_profile = classification_result.user_profile
        risk_profile = classification_result.risk_profile
        
        # Step 2: Retrieve relevant documents
        search_results = document_retriever.retrieve_for_user_query(
            request.user_input, user_profile, risk_profile, max_results=10
        )
        
        # Step 3: Analyze compliance
        compliance_result = compliance_engine.analyze_compliance(
            user_profile, risk_profile, search_results
        )
        
        # Step 4: Generate product suggestions if requested
        if request.include_product_suggestions:
            # Add product suggestions to equipment items
            for item in compliance_result.safety_recommendation.mandatory_equipment:
                item.product_suggestions = recommendation_generator._get_product_suggestions_for_item(
                    item, user_profile
                )
            
            for item in compliance_result.safety_recommendation.recommended_equipment:
                item.product_suggestions = recommendation_generator._get_product_suggestions_for_item(
                    item, user_profile
                )
        
        # Step 5: Generate cost analysis if requested
        cost_analysis = None
        if request.include_cost_analysis:
            cost_analysis = recommendation_generator.generate_cost_analysis(
                compliance_result.safety_recommendation, user_profile
            )
        
        # Convert to response format
        response = RecommendationResponse(
            success=True,
            message="Συστάσεις ασφαλείας δημιουργήθηκαν επιτυχώς",
            user_profile=user_profile.model_dump(),
            risk_profile=risk_profile.model_dump(),
            compliance_level=compliance_result.compliance_level,
            compliance_score=compliance_result.compliance_score,
            legal_analysis=compliance_result.legal_analysis,
            mandatory_equipment=[
                {
                    "name": item.name,
                    "description": item.description,
                    "category": item.category.value,
                    "requirement_type": item.requirement_type.value,
                    "quantity": item.quantity,
                    "specifications": item.specifications,
                    "legal_citations": item.legal_citations,
                    "covered_risks": item.covered_risks,
                    "usage_instructions": item.usage_instructions,
                    "product_suggestions": getattr(item, 'product_suggestions', [])
                }
                for item in compliance_result.safety_recommendation.mandatory_equipment
            ],
            recommended_equipment=[
                {
                    "name": item.name,
                    "description": item.description,
                    "category": item.category.value,
                    "requirement_type": item.requirement_type.value,
                    "quantity": item.quantity,
                    "specifications": item.specifications,
                    "legal_citations": item.legal_citations,
                    "covered_risks": item.covered_risks,
                    "usage_instructions": item.usage_instructions,
                    "product_suggestions": getattr(item, 'product_suggestions', [])
                }
                for item in compliance_result.safety_recommendation.recommended_equipment
            ],
            optional_equipment=[
                {
                    "name": item.name,
                    "description": item.description,
                    "category": item.category.value,
                    "requirement_type": item.requirement_type.value,
                    "quantity": item.quantity,
                    "specifications": item.specifications,
                    "legal_citations": item.legal_citations,
                    "covered_risks": item.covered_risks,
                    "usage_instructions": item.usage_instructions,
                    "product_suggestions": getattr(item, 'product_suggestions', [])
                }
                for item in compliance_result.safety_recommendation.optional_equipment
            ],
            training_requirements=compliance_result.safety_recommendation.training_requirements,
            emergency_procedures=compliance_result.safety_recommendation.emergency_procedures,
            maintenance_requirements=compliance_result.safety_recommendation.maintenance_requirements,
            applicable_laws=compliance_result.safety_recommendation.applicable_laws,
            compliance_deadlines=compliance_result.safety_recommendation.compliance_deadlines,
            inspection_requirements=compliance_result.safety_recommendation.inspection_requirements,
            warnings=compliance_result.safety_recommendation.warnings,
            special_considerations=compliance_result.safety_recommendation.special_considerations,
            next_steps=compliance_result.safety_recommendation.next_steps,
            cost_analysis=cost_analysis.model_dump() if cost_analysis else None,
            processing_time=time.time() - start_time,
            confidence_score=compliance_result.confidence_score,
            sources_consulted=compliance_result.sources_consulted
        )
        
        return response
        
    except Exception as e:
        return RecommendationResponse(
            success=False,
            message=f"Σφάλμα κατά τη δημιουργία συστάσεων: {str(e)}",
            compliance_level="unknown",
            compliance_score=0.0,
            legal_analysis="",
            processing_time=time.time() - start_time,
            confidence_score=0.0
        )


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Chat interface for interactive safety recommendations
    """
    try:
        # For now, treat chat as a recommendation request
        # In a full implementation, this would maintain conversation context
        
        recommendation_request = RecommendationRequest(
            user_input=request.message,
            include_cost_analysis=True,
            include_product_suggestions=True
        )
        
        recommendation_response = await get_safety_recommendations(recommendation_request)
        
        # Generate a chat-friendly response
        if recommendation_response.success:
            chat_response = f"""
            Βάσει της περιγραφής σας, εδώ είναι οι συστάσεις ασφαλείας:
            
            **Υποχρεωτικός Εξοπλισμός:**
            {len(recommendation_response.mandatory_equipment)} είδη
            
            **Συνιστώμενος Εξοπλισμός:**
            {len(recommendation_response.recommended_equipment)} είδη
            
            **Επόμενα Βήματα:**
            {', '.join(recommendation_response.next_steps[:3])}
            
            Θέλετε να δείτε λεπτομερείς πληροφορίες για κάποιο συγκεκριμένο εξοπλισμό;
            """
        else:
            chat_response = "Λυπάμαι, δεν μπόρεσα να δημιουργήσω συστάσεις. Παρακαλώ δοκιμάστε ξανά."
        
        return ChatResponse(
            success=recommendation_response.success,
            message="Chat response generated",
            response=chat_response,
            conversation_id=request.conversation_id or "default",
            recommendations=recommendation_response if recommendation_response.success else None
        )
        
    except Exception as e:
        return ChatResponse(
            success=False,
            message=f"Chat error: {str(e)}",
            response="Λυπάμαι, προέκυψε σφάλμα. Παρακαλώ δοκιμάστε ξανά.",
            conversation_id=request.conversation_id or "default"
        )


@app.post("/upload-document", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    document_type: str = "legal_regulation",
    source: str = "manual",
    title: str = None
):
    """
    Upload and process a document for the knowledge base
    """
    start_time = time.time()
    
    try:
        # Save uploaded file temporarily
        temp_path = f"/tmp/{file.filename}"
        with open(temp_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Process document
        from ..rag.models import DocumentType, DocumentSource
        
        result = document_processor.process_document(
            temp_path,
            DocumentType(document_type),
            DocumentSource(source),
            {"title": title or file.filename}
        )
        
        # Add chunks to vector store if processing was successful
        if result.chunks_created > 0:
            # In a full implementation, we would store the chunks and add them to vector store
            pass
        
        # Clean up temp file
        os.unlink(temp_path)
        
        return DocumentUploadResponse(
            success=True,
            message=f"Document processed successfully",
            document_id=result.document_id,
            chunks_created=result.chunks_created,
            processing_time=time.time() - start_time,
            errors=result.errors,
            warnings=result.warnings
        )
        
    except Exception as e:
        return DocumentUploadResponse(
            success=False,
            message=f"Error processing document: {str(e)}",
            document_id="",
            chunks_created=0,
            processing_time=time.time() - start_time,
            errors=[str(e)]
        )


@app.post("/search", response_model=SearchResponse)
async def search_documents(request: SearchRequest):
    """
    Search the document knowledge base
    """
    start_time = time.time()
    
    try:
        from ..rag.models import SearchQuery, DocumentType, DocumentSource
        
        # Convert string types to enums
        doc_types = [DocumentType(dt) for dt in request.document_types] if request.document_types else []
        sources = [DocumentSource(s) for s in request.sources] if request.sources else []
        
        search_query = SearchQuery(
            query_text=request.query,
            document_types=doc_types,
            sources=sources,
            max_results=request.max_results,
            min_score=request.min_score
        )
        
        results = vector_store.search(search_query)
        
        # Convert to response format
        search_results = [
            SearchResultResponse(
                document_id=result.document.id,
                title=result.document.title,
                content=result.document.content[:500] + "..." if len(result.document.content) > 500 else result.document.content,
                score=result.score,
                relevance_explanation=result.relevance_explanation,
                legal_citations=result.legal_citations,
                metadata=result.document.metadata
            )
            for result in results
        ]
        
        return SearchResponse(
            success=True,
            message=f"Found {len(search_results)} results",
            results=search_results,
            total_results=len(search_results),
            processing_time=time.time() - start_time
        )
        
    except Exception as e:
        return SearchResponse(
            success=False,
            message=f"Search error: {str(e)}",
            results=[],
            total_results=0,
            processing_time=time.time() - start_time
        )


@app.get("/stats")
async def get_statistics():
    """Get system statistics"""
    try:
        stats = {
            "vector_store": vector_store.get_collection_stats() if vector_store else {},
            "services": {
                "classifier": "ready" if classifier else "not_ready",
                "vector_store": "ready" if vector_store else "not_ready",
                "document_processor": "ready" if document_processor else "not_ready",
                "compliance_engine": "ready" if compliance_engine else "not_ready"
            }
        }
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(
        "src.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
