#!/usr/bin/env python3
"""
Setup script for PDF Data Extractor
"""

import subprocess
import sys
import os
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("Error: Python 3.8 or higher is required.")
        sys.exit(1)
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor} detected")

def install_requirements():
    """Install required packages."""
    print("Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ All packages installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"Error installing packages: {e}")
        sys.exit(1)

def check_system_dependencies():
    """Check for system dependencies."""
    print("Checking system dependencies...")
    
    # Check for Java (required by tabula-py)
    try:
        subprocess.run(["java", "-version"], capture_output=True, check=True)
        print("✓ Java detected")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("⚠ Java not found. tabula-py may not work properly.")
        print("  Install Java Runtime Environment (JRE) for full functionality.")
    
    # Check for Ghostscript (required by camelot-py)
    try:
        subprocess.run(["gs", "--version"], capture_output=True, check=True)
        print("✓ Ghostscript detected")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("⚠ Ghostscript not found. camelot-py may not work properly.")
        print("  Install Ghostscript for full functionality.")

def create_directories():
    """Create necessary directories."""
    print("Creating directories...")
    
    directories = ["output", "output/individual_tables"]
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✓ Created directory: {directory}")

def main():
    """Main setup function."""
    print("PDF Data Extractor Setup")
    print("=" * 30)
    
    # Check Python version
    check_python_version()
    
    # Check system dependencies
    check_system_dependencies()
    
    # Install Python packages
    install_requirements()
    
    # Create directories
    create_directories()
    
    print("\n" + "=" * 30)
    print("Setup complete!")
    print("\nTo run the script:")
    print("  cd source")
    print("  python pdf_table_extractor.py")
    print("\nOr as a Jupyter notebook:")
    print("  jupyter notebook pdf_table_extractor.py")

if __name__ == "__main__":
    main() 