#!/bin/bash
# Safe Python Runner for Extension Development
# Prevents creation of __pycache__ directories that break Chrome extensions

# Set environment variable to prevent cache creation
export PYTHONDONTWRITEBYTECODE=1

# Run Python with -B flag (no bytecode generation)
echo "🚀 Running Python safely (no cache files will be created)"
echo "Command: python3 -B $@"
echo "----------------------------------------"

python3 -B "$@"

echo "----------------------------------------"
echo "✅ Python execution completed"
echo "💡 No cache files were created - extension is safe to load!"
