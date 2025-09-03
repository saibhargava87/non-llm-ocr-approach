#!/usr/bin/env python3
"""
Extension Health Check Script
Checks if the extension directory is ready for Chrome loading
"""

import os
import sys

def check_extension_health():
    """Check if extension directory is clean and ready for Chrome"""
    print("🔍 Chrome Extension Health Check")
    print("=" * 40)
    
    issues = []
    
    # Check for problematic directories
    for item in os.listdir('.'):
        if item.startswith('_'):
            issues.append(f"❌ Directory/file starting with '_': {item}")
    
    # Check for Python cache files
    if os.path.exists('__pycache__'):
        issues.append("❌ Python cache directory found: __pycache__")
    
    # Check for required files
    required_files = [
        'manifest.json',
        'popup.html',
        'popup.js',
        'popup.css',
        'background.js',
        'offscreen.html',
        'offscreen.js'
    ]
    
    for file in required_files:
        if not os.path.exists(file):
            issues.append(f"❌ Missing required file: {file}")
    
    # Check manifest.json
    if os.path.exists('manifest.json'):
        try:
            with open('manifest.json', 'r') as f:
                content = f.read()
                if '"manifest_version": 3' not in content:
                    issues.append("⚠️  Manifest version should be 3")
        except:
            issues.append("❌ Cannot read manifest.json")
    
    # Report results
    if issues:
        print("🚨 Issues found:")
        for issue in issues:
            print(f"   {issue}")
        print(f"\n💡 To fix: Run 'python3 clean_extension.py'")
        return False
    else:
        print("✅ Extension directory is clean and ready!")
        print("✅ All required files present")
        print("✅ No problematic directories found")
        print("\n🚀 Ready to load in Chrome!")
        return True

if __name__ == '__main__':
    success = check_extension_health()
    sys.exit(0 if success else 1)
