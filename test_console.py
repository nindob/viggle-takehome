#!/usr/bin/env python3
"""
Test script for the Free-Chat RPG console application with API key.
"""

import os
import sys

# Set the Gemini API key
os.environ['GEMINI_API_KEY'] = 'AIzaSyAJPn0HEYLmxHo5SAzYsbk6Vv9RUOy0RIA'

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import and run the main application
from src.main import main

if __name__ == "__main__":
    main()
