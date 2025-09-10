try:
    import google.generativeai as genai
    GENAI_AVAILABLE = True
except ImportError:
    print("⚠️  google-generativeai not installed. Install with: pip install google-generativeai")
    genai = None
    GENAI_AVAILABLE = False

from app.models.schemas import ChatResponse, LanguageCode
from app.services.language_service import LanguageService
from app.core.config import settings
import logging
import json
import uuid
from datetime import datetime

logger = logging.getLogger(__name__)

# Configure Gemini if available
if GENAI_AVAILABLE and genai and settings.GEMINI_API_KEY and settings.GEMINI_API_KEY != "your_gemini_api_key_here":
    try:
        genai.configure(api_key=settings.GEMINI_API_KEY)
        logger.info("Gemini API configured successfully")
    except Exception as e:
        logger.error(f"Gemini configuration failed: {e}")
        GENAI_AVAILABLE = False
else:
    GENAI_AVAILABLE = False
    if not settings.GEMINI_API_KEY or settings.GEMINI_API_KEY == "your_gemini_api_key_here":
        logger.warning("Gemini API key not properly set in .env file")


class ChatService:
    """Simplified service for handling chat interactions with Gemini only"""
    
    def __init__(self):
        self.language_service = LanguageService()
        if GENAI_AVAILABLE and genai:
            try:
                self.model = genai.GenerativeModel('gemini-1.5-flash')  # Updated model name
                logger.info("Gemini model initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Gemini model: {e}")
                self.model = None
        else:
            self.model = None
            logger.warning("Gemini not available - using fallback responses")
        
    async def process_chat(
        self,
        message: str,
        language: str,
        session_id: str = None,
        user_id: str = None,
        context: dict = None
    ) -> ChatResponse:
        """Process chat message and generate response - FAST VERSION"""
        
        if not session_id:
            session_id = str(uuid.uuid4())
        
        try:
            # Check if the question is tourism-related
            if not self._is_tourism_related(message):
                response = self._get_non_tourism_response(language)
            else:
                # Simple, fast response generation for tourism questions
                response = await self._generate_fast_response(message, language)
            
            return ChatResponse(
                message=response,
                language=language,
                sources=[],
                structured_data=None,
                session_id=session_id,
                suggestions=[]
            )
            
        except Exception as e:
            logger.error(f"Chat processing error: {e}")
            return ChatResponse(
                message=self._get_fallback_response(language),
                language=language,
                sources=[],
                structured_data=None,
                session_id=session_id,
                suggestions=[]
            )
    
    def _is_tourism_related(self, message: str) -> bool:
        """Check if the message is related to tourism"""
        # Convert to lowercase for checking
        msg_lower = message.lower()
        
        # Non-tourism keywords that should be rejected
        non_tourism_keywords = [
            'programming', 'code', 'cpp', 'python', 'javascript', 'java', 'html', 'css',
            'algorithm', 'function', 'variable', 'array', 'loop', 'palindrome', 'sorting',
            'computer', 'software', 'hardware', 'technology', 'app development',
            'mathematics', 'physics', 'chemistry', 'biology', 'science',
            'business', 'finance', 'stock market', 'investment', 'economics',
            'medical', 'health', 'medicine', 'doctor', 'disease', 'treatment',
            'sports', 'cricket', 'football', 'politics', 'election', 'government policy'
        ]
        
        # Tourism keywords that should be accepted
        tourism_keywords = [
            'jharkhand', 'ranchi', 'hundru', 'betla', 'dassam', 'jonha', 'netarhat',
            'falls', 'waterfall', 'park', 'national park', 'forest', 'wildlife',
            'temple', 'festival', 'sarhul', 'tribal', 'culture', 'tradition',
            'visit', 'travel', 'trip', 'tour', 'tourism', 'tourist', 'guide',
            'hotel', 'accommodation', 'booking', 'transport', 'food', 'restaurant',
            'place', 'destination', 'attraction', 'sight seeing', 'holiday', 'vacation'
        ]
        
        # Check for non-tourism keywords
        for keyword in non_tourism_keywords:
            if keyword in msg_lower:
                return False
        
        # Check for tourism keywords
        for keyword in tourism_keywords:
            if keyword in msg_lower:
                return True
        
        # If no clear indicators, assume it might be tourism-related
        # (to avoid false negatives for vague questions)
        return True

    def _get_non_tourism_response(self, language: str) -> str:
        """Get response for non-tourism questions"""
        responses = {
            'hi': "मैं केवल झारखंड पर्यटन की जानकारी के लिए विशेषज्ञ हूँ। कृपया झारखंड के घूमने की जगहों, त्योहारों, खाना या यात्रा के बारे में पूछें। 🏔️",
            'en': "I am specialized only for Jharkhand tourism information. Please ask about places to visit, festivals, food, or travel in Jharkhand. 🏔️",
            'hin': "Main sirf Jharkhand tourism ke liye expert hoon yaar. Please Jharkhand ke places, festivals, food ya travel ke baare mein poocho. 🏔️"
        }
        return responses.get(language, responses['hi'])

    async def _generate_fast_response(self, user_message: str, language: str) -> str:
        """Generate fast response using simplified Gemini prompt"""
        try:
            if not self.model:
                logger.info("Gemini model not available, using intelligent fallback")
                return self._get_intelligent_response(user_message, language)
            
            # Super simple prompt for speed
            if language == 'hi':
                prompt = f"आप झारखंड का टूरिज्म गाइड हैं। इस सवाल का छोटा जवाब हिंदी में दें: {user_message}"
            elif language == 'hin':
                prompt = f"You are a Jharkhand tourism guide. Answer this in Hinglish style: {user_message}"
            else:
                prompt = f"You are a Jharkhand tourism guide. Give a short answer: {user_message}"
            
            logger.info("Sending simplified request to Gemini API...")
            response = self.model.generate_content(prompt)
            
            if response and hasattr(response, 'text') and response.text:
                logger.info("Gemini API response received successfully")
                return response.text.strip()
            else:
                logger.warning("Gemini API returned empty response")
                return self._get_intelligent_response(user_message, language)
            
        except Exception as e:
            logger.error(f"Gemini API error (likely quota exceeded): {e}")
            return self._get_intelligent_response(user_message, language)
        """Build simplified system prompt for Gemini"""
        
        language_instructions = {
            'hi': "उत्तर हिंदी में दें। एक मित्रवत स्थानीय गाइड की तरह व्यवहार करें।",
            'en': "Reply in English. Act as a friendly local guide.",
            'hin': "Reply in Hinglish (mix of Hindi and English). Be casual and friendly.",
            'kha': "Reply in Nagpuri/Khortha if possible, otherwise Hindi.",
            'sat': "Reply in Santali if possible, otherwise Hindi.",
            'ho': "Reply in Ho language if possible, otherwise Hindi.",
            'kur': "Reply in Kurukh if possible, otherwise Hindi.",
            'mun': "Reply in Mundari if possible, otherwise Hindi."
        }
        
        prompt = f"""You are JharkhandGuide — a specialized multilingual tourism assistant ONLY for Jharkhand state tourism in India.

LANGUAGE INSTRUCTION: {language_instructions.get(language, language_instructions['hi'])}

STRICT TOURISM-ONLY RULES:
1. ONLY answer questions related to Jharkhand state tourism, travel, attractions, culture, festivals, food, accommodation, and transportation
2. For ANY non-tourism questions (programming, general knowledge, other topics), politely say: "I am specialized only for Jharkhand tourism information. Please ask about places to visit, festivals, food, or travel in Jharkhand."
3. Always reply ONLY in the user's detected language
4. Keep responses under 250 words
5. Include ONE actionable next step for tourism (visit, book, contact, etc.)
6. For restricted/tribal areas, provide official contact information

JHARKHAND TOURISM SPECIALIZATION:
- Waterfalls: Hundru Falls (98m, 45km from Ranchi), Dassam Falls, Jonha Falls
- National Parks: Betla (tigers, elephants), Palamau, Hazaribagh
- Hill Stations: Netarhat (sunrise point), Ranchi (capital)
- Religious Sites: Deoghar (Baidyanath temple), Parasnath Hill
- Tribal Culture: Sarhul Festival, Ho/Santali/Mundari traditions
- Adventure: Trekking, wildlife safari, river rafting

SAFETY & PERMITS:
- Always mention permits for national parks
- Emergency: Jharkhand Tourism 0651-2446041
- Respect tribal customs and restricted areas

USER QUERY: {user_message}

If this query is NOT about Jharkhand tourism, politely redirect. Otherwise, provide helpful tourism information."""
        
        return prompt
    
    async def _generate_response(self, system_prompt: str, user_message: str, language: str) -> str:
        """Generate response using Gemini"""
        try:
            if not self.model:
                logger.info("Gemini model not available, using fallback response")
                return self._get_fallback_response(language)
                
            full_prompt = f"{system_prompt}\n\nUser Query: {user_message}\n\nResponse:"
            
            logger.info("Sending request to Gemini API...")
            response = self.model.generate_content(full_prompt)
            
            if response and hasattr(response, 'text') and response.text:
                logger.info("Gemini API response received successfully")
                return response.text
            else:
                logger.warning("Gemini API returned empty response")
                return self._get_fallback_response(language)
            
        except Exception as e:
            logger.error(f"Gemini response generation error: {e}")
            return self._get_fallback_response(language)
    
    def _extract_structured_data(self, response: str) -> dict:
        """Extract structured data (like itineraries) from response"""
        # Look for JSON blocks in response
        try:
            # Simple pattern matching for structured content
            if "itinerary" in response.lower() or "day 1" in response.lower():
                return {"type": "itinerary", "detected": True}
        except:
            pass
        return None
    
    def _extract_sources(self, relevant_content: list) -> list:
        """Extract source URLs from relevant content"""
        sources = []
        for content in relevant_content[:2]:  # Max 2 sources
            if 'source_url' in content:
                sources.append(content['source_url'])
        return sources
    
    async def _generate_suggestions(self, message: str, language: str) -> list:
        """Generate conversation suggestions"""
        suggestions = {
            'hi': [
                "क्या आप प्रसिद्ध झरनों के बारे में जानना चाहेंगे?",
                "राष्ट्रीय उद्यानों की जानकारी चाहिए?",
                "स्थानीय त्योहारों के बारे में पूछें"
            ],
            'en': [
                "Would you like to know about famous waterfalls?",
                "Need information about national parks?",
                "Ask about local festivals"
            ]
        }
        return suggestions.get(language, suggestions['hi'])[:3]
    
    def _get_fallback_response(self, language: str) -> str:
        """Get fallback response when main processing fails"""
        
        # Smart fallback with actual tourism info
        tourism_responses = {
            'hi': """🏔️ झारखंड में कई खूबसूरत स्थान हैं:

🌊 **हुंडरू जलप्रपात** - रांची से 45 किमी, 98 मीटर ऊंचा
🐅 **बेतला राष्ट्रीय उद्यान** - बाघ और हाथियों के लिए प्रसिद्ध  
🏛️ **रांची** - राजधानी शहर, पहाड़ियों से घिरा
🎉 **सरहुल त्योहार** - आदिवासी समुदाय का मुख्य त्योहार

अधिक जानकारी के लिए झारखंड पर्यटन: 📞 0651-2446041""",
            
            'en': """🏔️ Jharkhand has many beautiful destinations:

🌊 **Hundru Falls** - 45km from Ranchi, 98m high waterfall
🐅 **Betla National Park** - Famous for tigers and elephants
🏛️ **Ranchi** - Capital city surrounded by hills  
🎉 **Sarhul Festival** - Major tribal community celebration

For more info contact Jharkhand Tourism: 📞 0651-2446041""",
            
            'hin': """🏔️ Jharkhand mein bahut saare beautiful places hai yaar:

🌊 **Hundru Falls** - Ranchi se 45km, ekdam mast waterfall
🐅 **Betla National Park** - Tigers aur elephants ke liye famous
🏛️ **Ranchi** - Capital city, hills se surrounded  
🎉 **Sarhul Festival** - Tribal logo ka main celebration

More info ke liye call karo: 📞 0651-2446041"""
        }
        
        response = tourism_responses.get(language, tourism_responses['hi'])
        
        # Add a note about technical issues
        tech_note = {
            'hi': "\n\n⚠️ तकनीकी समस्या के कारण यह बेसिक जानकारी है। कृपया दोबारा प्रयास करें।",
            'en': "\n\n⚠️ This is basic info due to technical issues. Please try again.",
            'hin': "\n\n⚠️ Technical problem ke wajah se basic info hai. Please try again."
        }
        
        return response + tech_note.get(language, tech_note['hi'])
    
    async def get_suggestions(self, message: str, context: dict = None) -> list:
        """Get conversation suggestions based on context"""
        return [
            "Tell me about Hundru Falls",
            "Plan a 3-day Ranchi itinerary", 
            "What are the famous festivals in Jharkhand?"
        ]
