#!/usr/bin/env python3
"""
Setup script for Hybrid-Model Automation Project
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8 or higher is required")
        print(f"Current version: {version.major}.{version.minor}.{version.micro}")
        return False
    print(f"✅ Python version {version.major}.{version.minor}.{version.micro} is compatible")
    return True

def install_dependencies():
    """Install Python dependencies"""
    if not run_command("pip install -r requirements.txt", "Installing Python dependencies"):
        return False
    
    # Install playwright browsers
    if not run_command("playwright install", "Installing Playwright browsers"):
        return False
    
    return True

def download_nltk_data():
    """Download required NLTK data"""
    nltk_script = """
import nltk
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')
try:
    nltk.data.find('corpora/words')
except LookupError:
    nltk.download('words')
print("NLTK data downloaded successfully")
"""
    
    if not run_command(f'python -c "{nltk_script}"', "Downloading NLTK data"):
        return False
    
    return True

def create_directories():
    """Create necessary directories"""
    directories = ['logs', 'screenshots', 'reports', 'test_code']
    
    for directory in directories:
        try:
            os.makedirs(directory, exist_ok=True)
            print(f"✅ Created directory: {directory}")
        except Exception as e:
            print(f"❌ Failed to create directory {directory}: {e}")
            return False
    
    return True

def test_installation():
    """Test if the installation was successful"""
    print("🧪 Testing installation...")
    
    try:
        # Test imports
        import playwright
        import rich
        import beautifulsoup4
        import textblob
        import nltk
        import PIL
        print("✅ All required packages imported successfully")
        
        # Test playwright
        from playwright.async_api import async_playwright
        print("✅ Playwright imported successfully")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import test failed: {e}")
        return False

def main():
    """Main setup function"""
    print("🔧 Hybrid-Model Automation Project Setup")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create directories
    if not create_directories():
        print("❌ Failed to create directories")
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("❌ Failed to install dependencies")
        sys.exit(1)
    
    # Download NLTK data
    if not download_nltk_data():
        print("❌ Failed to download NLTK data")
        sys.exit(1)
    
    # Test installation
    if not test_installation():
        print("❌ Installation test failed")
        sys.exit(1)
    
    print("\n🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Run the application: python main.py")
    print("2. Choose your testing option from the menu")
    print("3. Enter a URL to test")
    print("\n📚 For more information, see README.md")
    print("\n🚀 Happy testing!")

if __name__ == "__main__":
    main() 