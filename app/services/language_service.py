try:
    from langdetect import detect, DetectorFactory
    # Set seed for consistent results
    DetectorFactory.seed = 0
    LANGDETECT_AVAILABLE = True
except ImportError:
    print("⚠️  langdetect not installed. Using basic language detection.")
    LANGDETECT_AVAILABLE = False

from typing import Dict, List
import re
import logging

logger = logging.getLogger(__name__)


class LanguageService:
    """Service for language detection and handling"""
    
    # Language mapping for supported languages
    LANGUAGE_MAPPING = {
        'hi': 'hi',  # Hindi
        'en': 'en',  # English
        'bn': 'hi',  # Bengali -> Hindi (fallback)
        'ur': 'hi',  # Urdu -> Hindi (fallback)
        # Regional languages will need special handling
    }
    
    # Common words/patterns for regional languages
    REGIONAL_PATTERNS = {
        'kha': ['khortha', 'nagpuri', 'sadri'],  # Nagpuri/Khortha
        'sat': ['santali', 'ol chiki'],  # Santali
        'ho': ['ho language'],  # Ho
        'kur': ['kurukh', 'oraon'],  # Kurukh
        'mun': ['mundari'],  # Mundari
    }
    
    # Hinglish detection patterns
    HINGLISH_PATTERNS = [
        r'\b(hai|nahi|kya|aur|mein|main|hum|tum|app|yaar|bhai|didi)\b',
        r'\bmain\s+going\b',
        r'\bkaise\s+\w+\b',
        r'\bwhere\s+hai\b'
    ]
    
    def detect_language(self, text: str) -> str:
        """
        Detect language from text with support for regional languages
        and code-switching patterns
        """
        try:
            text = text.lower().strip()
            
            # Check for regional language indicators
            for lang_code, patterns in self.REGIONAL_PATTERNS.items():
                for pattern in patterns:
                    if pattern in text:
                        logger.info(f"Regional language detected: {lang_code}")
                        return lang_code
            
            # Check for Hinglish patterns
            if self._is_hinglish(text):
                logger.info("Hinglish detected")
                return 'hin'
            
            # Use langdetect for major languages if available
            if LANGDETECT_AVAILABLE:
                detected = detect(text)
                mapped_lang = self.LANGUAGE_MAPPING.get(detected, 'hi')
            else:
                # Simple fallback: if text contains English words, assume English
                english_words = ['the', 'and', 'is', 'in', 'to', 'of', 'a', 'for', 'on', 'with']
                if any(word in text.lower().split() for word in english_words):
                    mapped_lang = 'en'
                else:
                    mapped_lang = 'hi'  # Default to Hindi
            
            logger.info(f"Language detected: {detected} -> {mapped_lang}")
            return mapped_lang
            
        except Exception as e:
            logger.warning(f"Language detection failed: {e}, defaulting to Hindi")
            return 'hi'
    
    def _is_hinglish(self, text: str) -> bool:
        """Check if text contains Hinglish patterns"""
        for pattern in self.HINGLISH_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        return False
    
    def get_language_name(self, code: str) -> str:
        """Get human-readable language name"""
        names = {
            'hi': 'Hindi',
            'en': 'English',
            'kha': 'Nagpuri/Khortha',
            'sat': 'Santali',
            'ho': 'Ho',
            'kur': 'Kurukh',
            'mun': 'Mundari',
            'hin': 'Hinglish'
        }
        return names.get(code, 'Hindi')
    
    def is_supported_language(self, code: str) -> bool:
        """Check if language is supported"""
        supported = ['hi', 'en', 'kha', 'sat', 'ho', 'kur', 'mun', 'hin']
        return code in supported
