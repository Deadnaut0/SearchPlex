#!/usr/bin/env python3
"""
Quick start script for SearchPlex
Runs the main application with optional setup
"""

import sys
import os
import subprocess

def main():
    """Start SearchPlex interface"""
    print("\n" + "=" * 60)
    print("  🔍 SearchPlex - Multi-Modal Search Engine")
    print("=" * 60 + "\n")
    
    # Check if dependencies are installed
    required_packages = [
        'nltk', 'sklearn', 'numpy', 'whoosh', 'PyQt5', 'cv2'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Missing packages: {', '.join(missing_packages)}")
        print("\n📋 Running setup first...\n")
        
        # Run setup
        if os.path.exists('setup.py'):
            subprocess.call([sys.executable, 'setup.py'])
        else:
            print("⚠️  setup.py not found. Please run: pip install -r requirements.txt")
            return 1
    
    # Launch interface
    print("\n✅ Starting SearchPlex...\n")
    try:
        from Interface import main as run_interface
        run_interface()
    except Exception as e:
        print(f"\n❌ Error starting application: {e}")
        print("\n💡 Try running setup first: python setup.py")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
