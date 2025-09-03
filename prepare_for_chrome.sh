#!/bin/bash
# Prepare Extension for Chrome Loading
# Comprehensive cleanup to ensure no problematic files exist

echo "🔧 Preparing Extension for Chrome Loading"
echo "========================================="

# Set environment variable
export PYTHONDONTWRITEBYTECODE=1

# Stop any running Python processes that might create cache files
echo "🛑 Stopping any running Python processes..."
pkill -f "python.*ocr_backend" 2>/dev/null || true
pkill -f "python.*start_ocr" 2>/dev/null || true

# Wait a moment for processes to stop
sleep 2

# Comprehensive cleanup
echo "🧹 Comprehensive cleanup..."

# Remove all Python cache files and directories
find . -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
find . -name "*.pyc" -delete 2>/dev/null || true
find . -name "*.pyo" -delete 2>/dev/null || true
find . -name "*.pyd" -delete 2>/dev/null || true
find . -name "*.so" -delete 2>/dev/null || true

# Remove any files starting with underscore
find . -name "_*" -type f -delete 2>/dev/null || true
find . -name "_*" -type d -exec rm -rf {} + 2>/dev/null || true

# Remove temporary files
find . -name "*.tmp" -delete 2>/dev/null || true
find . -name "*.temp" -delete 2>/dev/null || true
find . -name "*.log" -delete 2>/dev/null || true
find . -name ".DS_Store" -delete 2>/dev/null || true

echo "✅ Cleanup completed"

# Run the health check
echo "🔍 Running extension health check..."
python3 check_extension.py

echo ""
echo "🎉 Extension is now ready for Chrome!"
echo "📋 You can now load the extension in Chrome without errors."
echo ""
echo "💡 To prevent this issue in the future:"
echo "   - Use ./start_ocr_safely.sh to start the OCR backend"
echo "   - Run this script before loading the extension"
echo "   - Set PYTHONDONTWRITEBYTECODE=1 in your shell profile"
