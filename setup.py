#!/usr/bin/env python3
"""
Setup script for SearchPlex - Multi-Modal Search Engine
Installs dependencies and initializes the application
"""

import subprocess
import sys
import os
import platform

def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)

def print_info(text):
    """Print info message"""
    print(f"ℹ️  {text}")

def print_success(text):
    """Print success message"""
    print(f"✅ {text}")

def print_error(text):
    """Print error message"""
    print(f"❌ {text}")

def run_command(command, description):
    """Run a shell command"""
    print_info(f"Running: {description}")
    try:
        subprocess.check_call(command, shell=True)
        print_success(f"{description} - Done!")
        return True
    except subprocess.CalledProcessError as e:
        print_error(f"Failed to {description}")
        return False

def install_dependencies():
    """Install required Python packages"""
    print_header("Installing Dependencies")
    
    requirements_file = "requirements.txt"
    if os.path.exists(requirements_file):
        cmd = f"{sys.executable} -m pip install -r {requirements_file}"
        return run_command(cmd, "Installing packages from requirements.txt")
    else:
        print_error("requirements.txt not found!")
        return False

def download_nltk_data():
    """Download NLTK data"""
    print_header("Downloading NLTK Data")
    
    try:
        import nltk
        print_info("Downloading NLTK stopwords...")
        nltk.download('stopwords', quiet=True)
        print_success("NLTK stopwords downloaded!")
        return True
    except Exception as e:
        print_error(f"Failed to download NLTK data: {e}")
        return False

def verify_imports():
    """Verify all required packages are installed"""
    print_header("Verifying Installations")
    
    packages = [
        ('nltk', 'NLTK'),
        ('sklearn', 'Scikit-learn'),
        ('numpy', 'NumPy'),
        ('whoosh', 'Whoosh'),
        ('PyQt5', 'PyQt5'),
        ('cv2', 'OpenCV'),
    ]
    
    all_ok = True
    for import_name, display_name in packages:
        try:
            __import__(import_name)
            print_success(f"{display_name} installed")
        except ImportError:
            print_error(f"{display_name} not found")
            all_ok = False
    
    # Optional packages
    optional = [
        ('librosa', 'Librosa (optional for better audio features)'),
        ('scipy', 'SciPy (optional)'),
    ]
    
    print_info("\nOptional packages:")
    for import_name, display_name in optional:
        try:
            __import__(import_name)
            print_success(f"{display_name} installed")
        except ImportError:
            print(f"⚠️  {display_name} not found (optional)")
    
    return all_ok

def main():
    """Main setup process"""
    print_header("SearchPlex Setup Wizard")
    print_info("This script will set up SearchPlex for you")
    
    # Detect OS
    os_name = platform.system()
    print_info(f"Detected OS: {os_name}")
    print_info(f"Python Version: {sys.version}")
    
    steps = [
        ("Installing Dependencies", install_dependencies),
        ("Downloading NLTK Data", download_nltk_data),
        ("Verifying Installations", verify_imports),
    ]
    
    success_count = 0
    for step_name, step_func in steps:
        if step_func():
            success_count += 1
        else:
            print_error(f"Step failed: {step_name}")
    
    # Final summary
    print_header("Setup Summary")
    print_info(f"Completed {success_count}/{len(steps)} steps")
    
    if success_count == len(steps):
        print_success("✨ Setup Complete! Ready to use SearchPlex")
        print_info("To start the application, run: python Interface.py")
        return 0
    else:
        print_error("⚠️  Some steps failed. Please check errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
