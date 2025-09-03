#!/usr/bin/env python3
"""
Clean Extension Directory
Removes Python cache files and other temporary files that can cause Chrome extension loading issues
"""

import os
import shutil
import glob

def clean_python_cache():
    """Remove Python cache files"""
    cache_patterns = [
        '__pycache__',
        '**/__pycache__',
        '*.pyc',
        '*.pyo',
        '*.pyd',
        '.Python',
        '*.so'
    ]
    
    removed_count = 0
    
    for pattern in cache_patterns:
        for file_path in glob.glob(pattern, recursive=True):
            try:
                if os.path.isdir(file_path):
                    shutil.rmtree(file_path)
                    print(f"✅ Removed directory: {file_path}")
                else:
                    os.remove(file_path)
                    print(f"✅ Removed file: {file_path}")
                removed_count += 1
            except Exception as e:
                print(f"⚠️  Could not remove {file_path}: {e}")
    
    return removed_count

def clean_temp_files():
    """Remove temporary files"""
    temp_patterns = [
        '*.tmp',
        '*.temp',
        '*.log',
        '.DS_Store',
        'Thumbs.db'
    ]
    
    removed_count = 0
    
    for pattern in temp_patterns:
        for file_path in glob.glob(pattern, recursive=True):
            try:
                os.remove(file_path)
                print(f"✅ Removed temp file: {file_path}")
                removed_count += 1
            except Exception as e:
                print(f"⚠️  Could not remove {file_path}: {e}")
    
    return removed_count

def main():
    """Main cleanup function"""
    print("🧹 Cleaning Extension Directory")
    print("=" * 40)
    
    # Set environment variable to prevent future cache creation
    os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
    print("🔧 Set PYTHONDONTWRITEBYTECODE=1 to prevent future cache creation")
    
    # Clean Python cache files
    print("\n🔍 Removing Python cache files...")
    cache_count = clean_python_cache()
    
    # Clean temporary files
    print("\n🔍 Removing temporary files...")
    temp_count = clean_temp_files()
    
    print("\n" + "=" * 40)
    print(f"🎉 Cleanup completed!")
    print(f"📊 Removed {cache_count + temp_count} files/directories")
    
    if cache_count > 0 or temp_count > 0:
        print("\n✅ Extension directory is now clean and ready for Chrome!")
        print("📋 You can now load the extension in Chrome without errors.")
    else:
        print("\n✨ Extension directory was already clean!")
    
    print("\n💡 To prevent this issue in the future:")
    print("   - Always run this script after using Python files")
    print("   - Set PYTHONDONTWRITEBYTECODE=1 in your shell profile")
    print("   - Use 'python3 -B' to run Python without bytecode generation")

if __name__ == "__main__":
    main()
