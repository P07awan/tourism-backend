from fastapi import APIRouter, HTTPException
from app.models.schemas import ChatRequest, ChatResponse
from app.services.chat_service import ChatService
from app.services.language_service import LanguageService
import logging

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """
    Main chat endpoint that handles multilingual tourism queries.
    
    Features:
    - Detects user language automatically
    - Retrieves relevant tourism content
    - Generates contextual responses using Gemini
    - Returns structured data for itineraries when applicable
    """
    try:
        logger.info(f"Chat request received: session_id={request.session_id}")
        
        # Initialize services
        language_service = LanguageService()
        chat_service = ChatService()
        
        # Detect language from user message
        detected_language = language_service.detect_language(request.message)
        logger.info(f"Detected language: {detected_language}")
        
        # Process chat request
        response = await chat_service.process_chat(
            message=request.message,
            language=detected_language,
            session_id=request.session_id,
            user_id=request.user_id,
            context=request.context
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Chat endpoint error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/suggest")
async def get_suggestions(request: ChatRequest):
    """Get conversation suggestions based on current context"""
    try:
        chat_service = ChatService()
        suggestions = await chat_service.get_suggestions(
            message=request.message,
            context=request.context
        )
        return {"suggestions": suggestions}
        
    except Exception as e:
        logger.error(f"Suggestions endpoint error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")
