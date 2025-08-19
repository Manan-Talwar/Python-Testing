#!/usr/bin/env python3
"""
Test script to verify Hybrid-Model Automation Project installation
"""

import sys
import os
import asyncio
from datetime import datetime

def test_imports():
    """Test if all required packages can be imported"""
    print("🧪 Testing package imports...")
    
    packages = [
        ('playwright', 'Playwright'),
        ('rich', 'Rich'),
        ('bs4', 'BeautifulSoup4'),
        ('textblob', 'TextBlob'),
        ('nltk', 'NLTK'),
        ('PIL', 'Pillow'),
        ('pandas', 'Pandas'),
        ('numpy', 'NumPy'),
        ('matplotlib', 'Matplotlib'),
        ('seaborn', 'Seaborn'),
        ('requests', 'Requests'),
        ('cv2', 'OpenCV'),
        ('pytest', 'Pytest'),
        ('allure_pytest', 'Allure Pytest')
    ]
    
    failed_imports = []
    
    for package, name in packages:
        try:
            __import__(package)
            print(f"✅ {name}")
        except ImportError as e:
            print(f"❌ {name}: {e}")
            failed_imports.append(name)
    
    if failed_imports:
        print(f"\n❌ Failed to import: {', '.join(failed_imports)}")
        return False
    
    print("✅ All packages imported successfully")
    return True

def test_project_structure():
    """Test if project structure is correct"""
    print("\n📁 Testing project structure...")
    
    required_files = [
        'main.py',
        'requirements.txt',
        'README.md',
        'setup.py',
        'src/__init__.py',
        'src/website_tester.py',
        'src/webapp_tester.py',
        'src/utils/__init__.py',
        'src/utils/logger.py',
        'src/utils/config.py',
        'src/utils/ai_analyzer.py'
    ]
    
    required_dirs = [
        'logs',
        'screenshots', 
        'reports',
        'test_code'
    ]
    
    missing_files = []
    missing_dirs = []
    
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
        else:
            print(f"✅ {file}")
    
    for directory in required_dirs:
        if not os.path.exists(directory):
            missing_dirs.append(directory)
        else:
            print(f"✅ {directory}/")
    
    if missing_files:
        print(f"\n❌ Missing files: {', '.join(missing_files)}")
        return False
    
    if missing_dirs:
        print(f"\n❌ Missing directories: {', '.join(missing_dirs)}")
        return False
    
    print("✅ Project structure is correct")
    return True

def test_ai_analyzer():
    """Test AI analyzer functionality"""
    print("\n🤖 Testing AI analyzer...")
    
    try:
        from src.utils.ai_analyzer import AIAnalyzer
        
        analyzer = AIAnalyzer()
        
        # Test text analysis
        test_text = "This is a test sentence with some content to analyze."
        result = analyzer.analyze_text_content(test_text)
        
        if result["status"] in ["PASS", "SKIPPED"]:
            print("✅ Text analysis working")
        else:
            print(f"❌ Text analysis failed: {result['details']}")
            return False
        
        # Test element detection
        test_html = """
        <html>
            <body>
                <form action="/test">
                    <input type="text" name="test">
                    <button type="submit">Submit</button>
                </form>
                <a href="/link">Test Link</a>
                <img src="/image.jpg" alt="Test Image">
            </body>
        </html>
        """
        
        elements = analyzer.detect_page_elements(test_html)
        
        if elements["status"] in ["PASS", "WARNING"]:
            print("✅ Element detection working")
        else:
            print(f"❌ Element detection failed: {elements['details']}")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ AI analyzer test failed: {e}")
        return False

def test_config():
    """Test configuration management"""
    print("\n⚙️ Testing configuration...")
    
    try:
        from src.utils.config import Config
        
        config = Config()
        
        # Test basic config access
        browser_config = config.get_browser_config()
        testing_config = config.get_testing_config()
        
        if browser_config and testing_config:
            print("✅ Configuration loading working")
        else:
            print("❌ Configuration loading failed")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def test_logger():
    """Test logging functionality"""
    print("\n📝 Testing logger...")
    
    try:
        from src.utils.logger import setup_logger
        
        logger = setup_logger("test_logger")
        logger.info("Test log message")
        
        # Check if log file was created
        log_files = [f for f in os.listdir('logs') if f.endswith('.log')]
        
        if log_files:
            print("✅ Logger working")
            return True
        else:
            print("❌ No log files created")
            return False
        
    except Exception as e:
        print(f"❌ Logger test failed: {e}")
        return False

async def test_playwright():
    """Test Playwright functionality"""
    print("\n🌐 Testing Playwright...")
    
    try:
        from playwright.async_api import async_playwright
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            # Test basic navigation
            await page.goto('data:text/html,<h1>Test Page</h1>')
            title = await page.title()
            
            await browser.close()
            
            if title == "Test Page":
                print("✅ Playwright working")
                return True
            else:
                print("❌ Playwright navigation failed")
                return False
        
    except Exception as e:
        print(f"❌ Playwright test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🔧 Hybrid-Model Automation Project - Installation Test")
    print("=" * 60)
    print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    tests = [
        ("Package Imports", test_imports),
        ("Project Structure", test_project_structure),
        ("AI Analyzer", test_ai_analyzer),
        ("Configuration", test_config),
        ("Logger", test_logger),
        ("Playwright", lambda: asyncio.run(test_playwright()))
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} PASSED")
            else:
                print(f"❌ {test_name} FAILED")
        except Exception as e:
            print(f"❌ {test_name} ERROR: {e}")
    
    print("\n" + "="*60)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Installation is working correctly.")
        print("\n📋 You can now run the application:")
        print("   python main.py")
        return True
    else:
        print("❌ Some tests failed. Please check the installation.")
        print("\n🔧 Try running setup again:")
        print("   python setup.py")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 