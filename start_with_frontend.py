#!/usr/bin/env python3
"""
Start JharkhandGuide with Frontend
This script starts both the API server and opens the web interface
"""

import webbrowser
import time
import threading
import os
import sys
from pathlib import Path

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

def start_server():
    """Start the FastAPI server"""
    print("🚀 Starting JharkhandGuide API server...")
    
    try:
        import uvicorn
        uvicorn.run(
            "app.main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
    except ImportError:
        print("❌ uvicorn not installed. Install with: pip install uvicorn")
    except Exception as e:
        print(f"❌ Error starting server: {e}")

def open_browser():
    """Open browser after server starts"""
    print("⏳ Waiting for server to start...")
    time.sleep(3)
    
    print("🌐 Opening web interface...")
    webbrowser.open("http://localhost:8000")

def check_frontend():
    """Check if frontend exists"""
    if not os.path.exists("frontend/index.html"):
        print("❌ Frontend not found at frontend/index.html")
        return False
    return True

def main():
    print("🎯 JharkhandGuide - Full Stack Startup")
    print("=" * 50)
    
    # Check environment
    if not os.path.exists('.env'):
        print("❌ .env file not found")
        sys.exit(1)
    
    if not check_frontend():
        print("❌ Frontend files missing")
        sys.exit(1)
    
    # Start browser in background
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    # Start server (blocking)
    try:
        start_server()
    except KeyboardInterrupt:
        print("\n👋 Server stopped. Goodbye!")

if __name__ == "__main__":
    main()
