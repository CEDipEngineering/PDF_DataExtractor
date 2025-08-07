#!/usr/bin/env python3
"""
Test script to verify PDF Data Extractor installation
"""

import sys
import importlib
from pathlib import Path

def test_imports():
    """Test if all required packages can be imported."""
    print("Testing package imports...")
    
    required_packages = [
        'pandas',
        'numpy',
        'PyPDF2',
        'pdfplumber',
        'tabula',
        'camelot',
        'cv2',  # OpenCV
        'PIL',  # Pillow
        'matplotlib',
        'seaborn'
    ]
    
    failed_imports = []
    
    for package in required_packages:
        try:
            importlib.import_module(package)
            print(f"✓ {package}")
        except ImportError as e:
            print(f"✗ {package}: {e}")
            failed_imports.append(package)
    
    if failed_imports:
        print(f"\nFailed to import: {', '.join(failed_imports)}")
        print("Please install missing packages: pip install -r requirements.txt")
        return False
    else:
        print("\n✓ All packages imported successfully!")
        return True

def test_pdf_processing():
    """Test basic PDF processing functionality."""
    print("\nTesting PDF processing...")
    
    try:
        import PyPDF2
        import pdfplumber
        
        # Test with a simple PDF if available
        assets_dir = Path("assets")
        pdf_files = list(assets_dir.glob("*.pdf"))
        
        if pdf_files:
            test_pdf = pdf_files[0]
            print(f"Testing with: {test_pdf.name}")
            
            # Test PyPDF2
            try:
                with open(test_pdf, 'rb') as f:
                    reader = PyPDF2.PdfReader(f)
                    print(f"✓ PyPDF2: {len(reader.pages)} pages")
            except Exception as e:
                print(f"✗ PyPDF2 error: {e}")
            
            # Test pdfplumber
            try:
                with pdfplumber.open(test_pdf) as pdf:
                    print(f"✓ pdfplumber: {len(pdf.pages)} pages")
            except Exception as e:
                print(f"✗ pdfplumber error: {e}")
                
        else:
            print("No PDF files found in assets directory for testing")
            
    except Exception as e:
        print(f"Error testing PDF processing: {e}")
        return False
    
    return True

def test_directory_structure():
    """Test if required directories exist."""
    print("\nTesting directory structure...")
    
    required_dirs = ["assets", "source", "output"]
    missing_dirs = []
    
    for directory in required_dirs:
        if Path(directory).exists():
            print(f"✓ {directory}/")
        else:
            print(f"✗ {directory}/ (missing)")
            missing_dirs.append(directory)
    
    if missing_dirs:
        print(f"\nMissing directories: {', '.join(missing_dirs)}")
        return False
    else:
        print("\n✓ All required directories exist!")
        return True

def main():
    """Main test function."""
    print("PDF Data Extractor - Installation Test")
    print("=" * 40)
    
    # Test imports
    imports_ok = test_imports()
    
    # Test directory structure
    dirs_ok = test_directory_structure()
    
    # Test PDF processing
    pdf_ok = test_pdf_processing()
    
    print("\n" + "=" * 40)
    if imports_ok and dirs_ok and pdf_ok:
        print("✓ All tests passed! Installation is complete.")
        print("\nYou can now run the script:")
        print("  cd source")
        print("  python pdf_table_extractor.py")
    else:
        print("✗ Some tests failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main() 