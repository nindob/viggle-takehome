#!/usr/bin/env python3
"""
Test script for the Free-Chat RPG web application with API key.
"""

import os
import sys

# Set the Gemini API key
os.environ['GEMINI_API_KEY'] = 'AIzaSyAJPn0HEYLmxHo5SAzYsbk6Vv9RUOy0RIA'

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import and run the web application
from src.web.app import app
import uvicorn
from src.config import get_settings

if __name__ == "__main__":
    settings = get_settings()
    print(f"Starting web server on {settings.web_host}:{settings.web_port}")
    uvicorn.run(
        "src.web.app:app",
        host=settings.web_host,
        port=settings.web_port,
        reload=settings.web_debug,
        log_level="info"
    )
