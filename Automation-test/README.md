# 🔧 Hybrid-Model Automation Project

A comprehensive AI-powered web testing and analysis tool that provides intelligent automation for both websites and web applications.

## 🌟 Features

### 🎯 Core Functionality
- **Interactive Menu System**: Three main options for different testing scenarios
- **AI-Powered Analysis**: Intelligent content analysis and element detection
- **Comprehensive Testing**: Automated testing of forms, links, images, videos, and more
- **Responsive Design Testing**: Multi-device viewport testing
- **Test Code Generation**: Auto-generates Playwright test scripts
- **Detailed Reporting**: Comprehensive test reports with screenshots

### 🌐 Website Testing (Option 1)
- **Smart Page Loading**: Waits for full page load including loaders/spinners
- **Content Analysis**: AI-powered text analysis with spell checking
- **Element Detection**: Automatic detection of forms, images, videos, links
- **Interactive Testing**: Tests forms with dummy data, validates links
- **Responsive Testing**: Tests across desktop, tablet, and mobile viewports
- **Test Generation**: Creates executable Playwright test code

### 📱 Web Application Testing (Option 2)
- **Login Support**: Optional credential-based authentication
- **Dashboard Testing**: Comprehensive application functionality testing
- **Navigation Testing**: Clicks through all available links and captures screenshots
- **State Management**: Tracks application state across different pages
- **Functionality Testing**: Tests forms, buttons, and interactive elements

### 🤖 AI Features
- **Natural Language Processing**: Text analysis and spell checking
- **Element Recognition**: Intelligent detection of page elements
- **Test Case Generation**: AI-generated test scenarios
- **Content Quality Assessment**: Sentiment analysis and readability scoring

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Windows 10/11 (tested on Windows 10.0.26100)

### Installation

1. **Clone or download the project**
   ```bash
   git clone <repository-url>
   cd Automation-test
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Playwright browsers**
   ```bash
   playwright install
   ```

4. **Run the application**
   ```bash
   python main.py
   ```

## 📋 Usage

### Main Menu Options

1. **🌐 Want to test Website**
   - Enter a website URL
   - System will automatically:
     - Navigate to the website
     - Wait for full page load (30 seconds)
     - Analyze page content using AI
     - Test all interactive elements
     - Generate responsive design screenshots
     - Create test code and reports

2. **📱 Want to test Web Application**
   - Enter web application URL
   - Optionally provide login credentials
   - System will automatically:
     - Navigate to the application
     - Perform login (if credentials provided)
     - Test application navigation
     - Capture screenshots of each page
     - Test application functionality
     - Generate comprehensive reports

3. **🚪 Exit**
   - Gracefully terminate the application

### Example Usage

```bash
$ python main.py

🔧 HYBRID-MODEL AUTOMATION PROJECT 🔧
AI-Powered Web Testing & Analysis Tool

┌─ Select Your Testing Option ─┐
│ 1  🌐 Want to test Website   │
│ 2  📱 Want to test Web App   │
│ 3  🚪 Exit                   │
└──────────────────────────────┘

Enter your choice: 1
Enter the website URL: https://example.com
```

## 📁 Project Structure

```
Automation-test/
├── main.py                 # Main application entry point
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── config.json            # Configuration file (auto-generated)
├── src/                   # Source code directory
│   ├── __init__.py
│   ├── website_tester.py  # Website testing module
│   ├── webapp_tester.py   # Web application testing module
│   └── utils/             # Utility modules
│       ├── __init__.py
│       ├── logger.py      # Logging utilities
│       ├── config.py      # Configuration management
│       └── ai_analyzer.py # AI analysis utilities
├── logs/                  # Log files (auto-generated)
├── screenshots/           # Screenshots (auto-generated)
├── reports/              # Test reports (auto-generated)
└── test_code/            # Generated test code (auto-generated)
```

## ⚙️ Configuration

The application uses a `config.json` file for configuration. Key settings include:

```json
{
  "browser": {
    "headless": false,
    "slow_mo": 100,
    "timeout": 30000,
    "viewport": {
      "width": 1920,
      "height": 1080
    }
  },
  "testing": {
    "wait_after_load": 30,
    "screenshot_quality": 90,
    "max_screenshots": 50,
    "responsive_breakpoints": [
      {"name": "desktop", "width": 1920, "height": 1080},
      {"name": "tablet", "width": 768, "height": 1024},
      {"name": "mobile", "width": 375, "height": 667}
    ]
  },
  "ai": {
    "spell_check": true,
    "content_analysis": true,
    "element_detection": true
  },
  "reporting": {
    "generate_html": true,
    "generate_json": true,
    "include_screenshots": true,
    "include_test_code": true
  }
}
```

## 🔧 Dependencies

### Core Dependencies
- **Playwright**: Browser automation and testing
- **Rich**: Beautiful terminal output and progress bars
- **BeautifulSoup4**: HTML parsing and analysis
- **TextBlob**: Natural language processing
- **NLTK**: Advanced text analysis
- **Pillow**: Image processing
- **Pandas**: Data analysis and reporting

### Testing Dependencies
- **Pytest**: Test framework
- **Pytest-asyncio**: Async test support
- **Allure-pytest**: Advanced reporting

## 📊 Output Files

### Screenshots
- `screenshots/initial_YYYYMMDD_HHMMSS.png` - Initial page screenshot
- `screenshots/responsive_desktop_YYYYMMDD_HHMMSS.png` - Desktop viewport
- `screenshots/responsive_tablet_YYYYMMDD_HHMMSS.png` - Tablet viewport
- `screenshots/responsive_mobile_YYYYMMDD_HHMMSS.png` - Mobile viewport

### Reports
- `reports/website_test_report_YYYYMMDD_HHMMSS.json` - Website test results
- `reports/webapp_test_report_YYYYMMDD_HHMMSS.json` - Web app test results

### Test Code
- `test_code/website_test_YYYYMMDD_HHMMSS.py` - Generated website tests
- `test_code/webapp_test_YYYYMMDD_HHMMSS.py` - Generated web app tests

### Logs
- `logs/automation_YYYYMMDD_HHMMSS.log` - Detailed execution logs

## 🎯 AI Analysis Features

### Content Analysis
- **Spell Checking**: Identifies spelling errors in text content
- **Sentiment Analysis**: Determines content sentiment (positive/negative/neutral)
- **Readability Scoring**: Calculates content readability metrics
- **Word Count**: Analyzes content length and structure

### Element Detection
- **Forms**: Detects and analyzes form structures
- **Images**: Identifies images and their attributes
- **Videos**: Finds video elements and iframes
- **Links**: Maps all hyperlinks and their destinations
- **Buttons**: Identifies interactive buttons and their properties

### Test Case Generation
- **Form Testing**: Generates form submission test cases
- **Link Validation**: Creates link navigation test cases
- **Image Testing**: Generates image loading and validation tests
- **Button Testing**: Creates button interaction test cases

## 🚨 Troubleshooting

### Common Issues

1. **Playwright Installation**
   ```bash
   # If playwright install fails, try:
   pip install playwright
   playwright install chromium
   ```

2. **NLTK Data Download**
   ```bash
   # If NLTK data is missing:
   python -c "import nltk; nltk.download('punkt'); nltk.download('words')"
   ```

3. **Permission Issues**
   - Ensure you have write permissions in the project directory
   - Run as administrator if needed on Windows

4. **Browser Issues**
   - Set `"headless": false` in config.json to see browser actions
   - Increase timeout values if pages load slowly

### Error Handling
- The application includes comprehensive error handling
- All errors are logged to the logs directory
- Failed tests are reported but don't stop the entire process
- Screenshots are captured even if some tests fail

## 🔒 Security Considerations

- **Credentials**: Login credentials are not stored or logged
- **URL Validation**: Input URLs are validated before processing
- **Safe Testing**: Tests use dummy data and don't submit real information
- **Error Logging**: Sensitive information is filtered from logs

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For issues and questions:
1. Check the troubleshooting section
2. Review the logs in the `logs/` directory
3. Create an issue with detailed error information

## 🎉 Acknowledgments

- **Playwright**: For excellent browser automation capabilities
- **Rich**: For beautiful terminal interfaces
- **TextBlob**: For natural language processing features
- **NLTK**: For advanced text analysis capabilities

---

**Happy Testing! 🚀** 