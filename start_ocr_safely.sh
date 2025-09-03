#!/bin/bash
# Safe OCR Backend Starter
# Prevents creation of __pycache__ directories that break Chrome extensions

echo "🚀 Starting OCR Backend Safely"
echo "========================================="

# Set environment variable to prevent cache creation
export PYTHONDONTWRITEBYTECODE=1

# Clean any existing cache files first
echo "🧹 Cleaning any existing cache files..."
find . -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
find . -name "*.pyc" -delete 2>/dev/null || true
find . -name "*.pyo" -delete 2>/dev/null || true

echo "✅ Cache files cleaned"

# Start the OCR backend with -B flag (no bytecode generation)
echo "🔧 Starting OCR backend with cache prevention..."
echo "Command: python3 -B ocr_backend.py"
echo "----------------------------------------"

python3 -B ocr_backend.py

echo "----------------------------------------"
echo "✅ OCR backend stopped"
echo "💡 No cache files were created - extension remains safe!"
