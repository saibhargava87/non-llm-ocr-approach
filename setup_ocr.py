#!/usr/bin/env python3
"""
Setup script for OCR Backend
Installs required dependencies and checks system requirements
"""

import subprocess
import sys
import os
import platform

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 7):
        print("❌ Python 3.7 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True

def install_requirements():
    """Install Python requirements"""
    try:
        print("📦 Installing Python dependencies...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Python dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def check_tesseract():
    """Check if Tesseract OCR is installed"""
    try:
        result = subprocess.run(['tesseract', '--version'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            version = result.stdout.split('\n')[0]
            print(f"✅ Tesseract OCR found: {version}")
            return True
    except (subprocess.TimeoutExpired, FileNotFoundError):
        pass
    
    print("❌ Tesseract OCR not found")
    print("\n📋 Installation instructions:")
    
    system = platform.system().lower()
    if system == "windows":
        print("Windows:")
        print("1. Download Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki")
        print("2. Install the .exe file")
        print("3. Add Tesseract to your PATH environment variable")
        print("4. Or uncomment and modify the tesseract_cmd path in ocr_backend.py")
    elif system == "darwin":  # macOS
        print("macOS:")
        print("1. Install using Homebrew: brew install tesseract")
        print("2. Or download from: https://github.com/tesseract-ocr/tesseract")
    elif system == "linux":
        print("Linux:")
        print("Ubuntu/Debian: sudo apt-get install tesseract-ocr")
        print("CentOS/RHEL: sudo yum install tesseract")
        print("Arch Linux: sudo pacman -S tesseract")
    
    return False

def create_directories():
    """Create necessary directories"""
    directories = ['uploads', 'outputs']
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✅ Created directory: {directory}")

def main():
    """Main setup function"""
    print("🚀 Setting up OCR Backend for Screen Recorder Extension")
    print("=" * 60)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install requirements
    if not install_requirements():
        sys.exit(1)
    
    # Check Tesseract
    tesseract_ok = check_tesseract()
    
    # Create directories
    create_directories()
    
    print("\n" + "=" * 60)
    if tesseract_ok:
        print("🎉 Setup completed successfully!")
        print("\n📋 Next steps:")
        print("1. Start the OCR backend: python ocr_backend.py")
        print("2. Load the Chrome extension in developer mode")
        print("3. Test the text extraction feature")
    else:
        print("⚠️  Setup completed with warnings")
        print("\n📋 Next steps:")
        print("1. Install Tesseract OCR (see instructions above)")
        print("2. Start the OCR backend: python ocr_backend.py")
        print("3. Load the Chrome extension in developer mode")
        print("4. Test the text extraction feature")
    
    print("\n🔗 OCR Backend will be available at: http://localhost:5001")
    print("📖 API Documentation:")
    print("  - Health check: GET /health")
    print("  - Extract text: POST /extract-text")
    print("  - Download file: GET /download/<filename>")

if __name__ == "__main__":
    main()
