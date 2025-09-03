#!/usr/bin/env python3
"""
Safe Python Runner for Extension Development
Runs Python scripts without creating cache files that break Chrome extensions
"""

import os
import sys
import subprocess

def run_python_safely(script_name, *args):
    """Run a Python script without creating cache files"""
    # Set environment variables to prevent cache creation
    env = os.environ.copy()
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    
    # Run the script with -B flag (no bytecode generation)
    cmd = [sys.executable, '-B', script_name] + list(args)
    
    print(f"🚀 Running {script_name} safely (no cache files will be created)")
    print(f"Command: {' '.join(cmd)}")
    print("-" * 50)
    
    try:
        result = subprocess.run(cmd, env=env, check=True)
        print("-" * 50)
        print("✅ Script completed successfully")
        return result.returncode
    except subprocess.CalledProcessError as e:
        print("-" * 50)
        print(f"❌ Script failed with exit code {e.returncode}")
        return e.returncode

def main():
    """Main function"""
    if len(sys.argv) < 2:
        print("Usage: python3 run_python_safely.py <script_name> [args...]")
        print("\nExamples:")
        print("  python3 run_python_safely.py text_parser.py")
        print("  python3 run_python_safely.py example_usage.py")
        print("  python3 run_python_safely.py ocr_backend.py")
        sys.exit(1)
    
    script_name = sys.argv[1]
    args = sys.argv[2:]
    
    if not os.path.exists(script_name):
        print(f"❌ Error: Script '{script_name}' not found")
        sys.exit(1)
    
    exit_code = run_python_safely(script_name, *args)
    sys.exit(exit_code)

if __name__ == '__main__':
    main()
