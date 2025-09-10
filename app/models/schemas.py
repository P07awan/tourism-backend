from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class LanguageCode(str, Enum):
    """Supported language codes"""
    HINDI = "hi"
    ENGLISH = "en"
    NAGPURI = "kha"
    KHORTHA = "kha"
    SANTALI = "sat"
    HO = "ho"
    KURUKH = "kur"
    MUNDARI = "mun"
    HINGLISH = "hin"


class ContentCategory(str, Enum):
    """Content categories for tourism information"""
    PLACES = "places"
    WATERFALLS = "waterfalls"
    NATIONAL_PARKS = "national_parks"
    FESTIVALS = "festivals"
    TRANSPORT = "transport"
    ACCOMMODATION = "accommodation"
    PERMITS = "permits"
    SAFETY = "safety"
    FOOD = "food"


class Location(BaseModel):
    """Geographic location information"""
    city: Optional[str] = None
    district: Optional[str] = None
    lat: Optional[float] = None
    lng: Optional[float] = None


class DiscoveryResult(BaseModel):
    """Result from content discovery"""
    title: str
    url: str
    language: LanguageCode
    category: ContentCategory
    reason: str


class TourismContent(BaseModel):
    """Normalized tourism content structure"""
    id: str
    type: ContentCategory
    title: str
    description: str = Field(..., min_length=50, max_length=400)
    detailed_text: str
    location: Location
    tags: List[str] = []
    opening_hours: Optional[str] = None
    best_time: Optional[str] = None
    entry_fee: Optional[str] = None
    contact: Optional[Dict[str, str]] = None
    images: List[str] = []
    source_url: str
    last_updated: datetime
    confidence: float = Field(..., ge=0.0, le=1.0)


class ChatMessage(BaseModel):
    """Chat message structure"""
    role: str  # "user" or "assistant"
    content: str
    language: Optional[LanguageCode] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ChatRequest(BaseModel):
    """Chat API request"""
    message: str
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None


class ChatResponse(BaseModel):
    """Chat API response"""
    message: str
    language: LanguageCode
    sources: List[str] = []
    structured_data: Optional[Dict[str, Any]] = None
    session_id: str
    suggestions: List[str] = []


class SessionRequest(BaseModel):
    """Session creation request"""
    user_id: Optional[str] = None
    initial_language: Optional[LanguageCode] = None
    context: Optional[Dict[str, Any]] = None


class SessionResponse(BaseModel):
    """Session response"""
    session_id: str
    created_at: datetime
    language: LanguageCode
    status: str = "active"


class KnowledgeIngestRequest(BaseModel):
    """Knowledge base ingestion request"""
    urls: List[str] = Field(..., max_items=100)
    categories: Optional[List[ContentCategory]] = None
    force_refresh: bool = False


class FeedbackRequest(BaseModel):
    """User feedback request"""
    session_id: str
    message_id: Optional[str] = None
    rating: int = Field(..., ge=1, le=5)
    feedback_text: Optional[str] = None
    category: Optional[str] = None


class ItineraryItem(BaseModel):
    """Itinerary item structure"""
    day: int
    time: Optional[str] = None
    place: str
    description: str
    location: Location
    duration: Optional[str] = None
    cost: Optional[str] = None
    tips: List[str] = []


class ItineraryResponse(BaseModel):
    """Structured itinerary response"""
    title: str
    duration: str
    total_cost: Optional[str] = None
    best_season: Optional[str] = None
    items: List[ItineraryItem]
    important_notes: List[str] = []
    emergency_contacts: List[Dict[str, str]] = []
