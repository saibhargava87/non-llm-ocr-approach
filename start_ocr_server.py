#!/usr/bin/env python3
"""
Start OCR Backend Server
Simple script to start the OCR backend with proper configuration
"""

import os
import sys
import subprocess
import time
from threading import Thread

def check_dependencies():
    """Check if all dependencies are installed"""
    try:
        import flask
        import cv2
        import pytesseract
        print("✅ All dependencies are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Run: python setup_ocr.py")
        return False

def check_tesseract():
    """Check if Tesseract is available"""
    try:
        import pytesseract
        pytesseract.get_tesseract_version()
        print("✅ Tesseract OCR is available")
        return True
    except Exception as e:
        print(f"❌ Tesseract OCR not available: {e}")
        print("Please install Tesseract OCR first")
        return False

def start_server():
    """Start the OCR backend server"""
    print("🚀 Starting OCR Backend Server...")
    print("📍 Server will be available at: http://localhost:5001")
    print("🛑 Press Ctrl+C to stop the server")
    print("-" * 50)
    
    try:
        # Start the Flask server
        subprocess.run([sys.executable, "ocr_backend.py"])
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting server: {e}")

def main():
    """Main function"""
    print("🔍 OCR Backend Server Startup")
    print("=" * 40)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Check Tesseract
    if not check_tesseract():
        print("\n⚠️  Tesseract OCR is not available")
        print("The server will start but OCR functionality may not work")
        response = input("Continue anyway? (y/N): ")
        if response.lower() != 'y':
            sys.exit(1)
    
    # Create directories
    os.makedirs('uploads', exist_ok=True)
    os.makedirs('outputs', exist_ok=True)
    
    # Start server
    start_server()

if __name__ == "__main__":
    main()
