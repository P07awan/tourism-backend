#!/usr/bin/env python3
"""
Quick Start Script for JharkhandGuide (Minimal Setup)
Run this to start the server immediately without external dependencies
"""

import os
import sys
from pathlib import Path

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

def check_environment():
    """Check if basic requirements are met"""
    print("🔍 Checking environment...")
    
    # Check if .env exists
    if not os.path.exists('.env'):
        print("❌ .env file not found")
        return False
    
    # Check if Gemini API key is set
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key or api_key == 'your_gemini_api_key_here':
        print("❌ GEMINI_API_KEY not set in .env file")
        print("   Please edit .env file and add your actual Gemini API key")
        return False
    
    print("✅ Environment check passed")
    return True

def create_directories():
    """Create necessary directories"""
    dirs = ['data', 'logs']
    for dir_name in dirs:
        os.makedirs(dir_name, exist_ok=True)
    print("✅ Directories created")

def start_server():
    """Start the FastAPI server"""
    print("🚀 Starting JharkhandGuide server...")
    print("📍 Server will be available at: http://localhost:8000")
    print("📖 API documentation at: http://localhost:8000/docs")
    print("🛑 Press Ctrl+C to stop")
    
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

if __name__ == "__main__":
    print("🎯 JharkhandGuide - Minimal Setup")
    print("=" * 50)
    
    if not check_environment():
        print("\n💡 Setup steps:")
        print("1. Make sure you have installed dependencies: pip install -r requirements.txt")
        print("2. Edit .env file and add your Gemini API key")
        print("3. Run this script again")
        sys.exit(1)
    
    create_directories()
    
    try:
        start_server()
    except KeyboardInterrupt:
        print("\n👋 Server stopped. Goodbye!")
    except Exception as e:
        print(f"\n❌ Error starting server: {e}")
        print("\n💡 Make sure you have installed dependencies:")
        print("   pip install -r requirements.txt")
