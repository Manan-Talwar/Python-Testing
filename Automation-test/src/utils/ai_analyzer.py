"""
AI-powered content analysis and element detection
"""

import re
from typing import List, Dict, Any, Tuple
from textblob import TextBlob
import nltk
from bs4 import BeautifulSoup
import requests
from PIL import Image
import io

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/words')
except LookupError:
    nltk.download('words')

class AIAnalyzer:
    """AI-powered content and element analyzer"""
    
    def __init__(self):
        self.spell_check_enabled = True
        self.content_analysis_enabled = True
        self.element_detection_enabled = True
        
    def analyze_text_content(self, text: str) -> Dict[str, Any]:
        """
        Analyze text content for spelling, grammar, and quality
        
        Args:
            text (str): Text to analyze
            
        Returns:
            Dict containing analysis results
        """
        if not text or not self.content_analysis_enabled:
            return {"status": "SKIPPED", "details": "No text to analyze"}
            
        results = {
            "status": "PASS",
            "word_count": 0,
            "spelling_errors": [],
            "grammar_issues": [],
            "sentiment": "neutral",
            "readability_score": 0
        }
        
        try:
            # Clean text
            clean_text = re.sub(r'\s+', ' ', text.strip())
            if not clean_text:
                return {"status": "SKIPPED", "details": "Empty text"}
            
            # Word count
            words = clean_text.split()
            results["word_count"] = len(words)
            
            # Spell check
            if self.spell_check_enabled:
                blob = TextBlob(clean_text)
                spelling_errors = []
                
                for word in blob.words:
                    if not word.isalpha():
                        continue
                    if word.lower() not in nltk.corpus.words.words():
                        spelling_errors.append(word)
                
                results["spelling_errors"] = spelling_errors
                
                if spelling_errors:
                    results["status"] = "FAIL"
                    results["details"] = f"Found {len(spelling_errors)} spelling errors"
            
            # Sentiment analysis
            blob = TextBlob(clean_text)
            polarity = blob.sentiment.polarity
            
            if polarity > 0.1:
                results["sentiment"] = "positive"
            elif polarity < -0.1:
                results["sentiment"] = "negative"
            else:
                results["sentiment"] = "neutral"
            
            # Basic readability score (Flesch Reading Ease approximation)
            sentences = len(blob.sentences)
            if sentences > 0 and results["word_count"] > 0:
                avg_sentence_length = results["word_count"] / sentences
                results["readability_score"] = max(0, 100 - avg_sentence_length * 2)
            
        except Exception as e:
            results["status"] = "ERROR"
            results["details"] = f"Analysis error: {str(e)}"
            
        return results
    
    def _classify_form_type(self, form_info):
        """Classify form type based on fields and button labels"""
        field_names = [inp.get('name', '').lower() for inp in form_info['inputs']]
        button_texts = [btn.lower() for btn in form_info.get('button_texts', [])]
        if any('login' in btn for btn in button_texts) or set(['username', 'password']).issubset(field_names):
            return 'login'
        if any('signup' in btn or 'register' in btn for btn in button_texts) or 'email' in field_names and 'password' in field_names:
            return 'signup'
        if any('forgot' in btn or 'reset' in btn for btn in button_texts) or 'email' in field_names:
            return 'forgot_password'
        if any('buy' in btn or 'sell' in btn for btn in button_texts) or any('quantity' in n or 'amount' in n for n in field_names):
            return 'transaction'
        return 'generic'

    def _extract_form_details(self, form):
        """Extract all fields, labels, placeholders, and button texts from a form"""
        form_info = {
            'action': form.get('action', ''),
            'method': form.get('method', 'get'),
            'inputs': [],
            'button_texts': [],
            'raw_html': str(form)
        }
        # Map input id/name to label
        labels = {}
        for label in form.find_all('label'):
            for_attr = label.get('for')
            if for_attr:
                labels[for_attr] = label.get_text(strip=True)
        # Extract inputs
        for inp in form.find_all(['input', 'textarea', 'select']):
            input_info = {
                'type': inp.get('type', inp.name),
                'name': inp.get('name', ''),
                'id': inp.get('id', ''),
                'required': inp.get('required') is not None,
                'placeholder': inp.get('placeholder', ''),
                'label': labels.get(inp.get('id', ''), '')
            }
            form_info['inputs'].append(input_info)
        # Extract button texts
        for btn in form.find_all(['button', 'input']):
            if btn.name == 'button' or (btn.name == 'input' and btn.get('type') in ['submit', 'button']):
                text = btn.get_text(strip=True) or btn.get('value', '')
                if text:
                    form_info['button_texts'].append(text)
        form_info['form_type'] = self._classify_form_type(form_info)
        return form_info

    def detect_page_elements(self, html_content: str) -> Dict[str, Any]:
        """
        Detect and analyze page elements from HTML content
        
        Args:
            html_content (str): HTML content to analyze
            
        Returns:
            Dict containing detected elements
        """
        if not html_content or not self.element_detection_enabled:
            return {"status": "SKIPPED", "details": "No HTML content"}
            
        results = {
            "status": "PASS",
            "forms": [],
            "images": [],
            "videos": [],
            "links": [],
            "buttons": [],
            "inputs": [],
            "total_elements": 0
        }
        
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Detect forms with enhanced extraction
            forms = soup.find_all('form')
            for form in forms:
                form_info = self._extract_form_details(form)
                results["forms"].append(form_info)
            
            # Detect images
            images = soup.find_all('img')
            for img in images:
                img_info = {
                    "src": img.get('src', ''),
                    "alt": img.get('alt', ''),
                    "title": img.get('title', ''),
                    "width": img.get('width', ''),
                    "height": img.get('height', '')
                }
                results["images"].append(img_info)
            
            # Detect videos
            videos = soup.find_all(['video', 'iframe'])
            for video in videos:
                video_info = {
                    "src": video.get('src', ''),
                    "type": video.name,
                    "width": video.get('width', ''),
                    "height": video.get('height', '')
                }
                results["videos"].append(video_info)
            
            # Detect links
            links = soup.find_all('a', href=True)
            for link in links:
                link_info = {
                    "href": link.get('href', ''),
                    "text": link.get_text(strip=True),
                    "title": link.get('title', ''),
                    "target": link.get('target', '')
                }
                results["links"].append(link_info)
            
            # Detect buttons
            buttons = soup.find_all(['button', 'input[type="button"]', 'input[type="submit"]'])
            for button in buttons:
                button_info = {
                    "text": button.get_text(strip=True) or button.get('value', ''),
                    "type": button.get('type', 'button'),
                    "id": button.get('id', ''),
                    "class": button.get('class', [])
                }
                results["buttons"].append(button_info)
            
            # Count total elements
            results["total_elements"] = len(forms) + len(images) + len(videos) + len(links) + len(buttons)
            
            if results["total_elements"] == 0:
                results["status"] = "WARNING"
                results["details"] = "No interactive elements detected"
            
        except Exception as e:
            results["status"] = "ERROR"
            results["details"] = f"Element detection error: {str(e)}"
            
        return results
    
    def _spell_and_label_check(self, form_info):
        """Check labels and placeholders for spelling/grammar issues and misleading names"""
        issues = []
        for inp in form_info['inputs']:
            label = inp.get('label', '')
            placeholder = inp.get('placeholder', '')
            for text in [label, placeholder]:
                if text:
                    blob = TextBlob(text)
                    for word in blob.words:
                        if word.isalpha() and word.lower() not in nltk.corpus.words.words():
                            issues.append(f"Possible spelling error in '{text}': {word}")
            # Flag misleading names
            if inp['name'] and inp['name'].lower() in ['asdf', 'test', 'foo', 'bar']:
                issues.append(f"Suspicious field name: {inp['name']}")
        return issues

    def _generate_form_test_cases(self, form_info):
        """Generate exhaustive test cases for a form"""
        cases = []
        # Required/optional, valid/invalid, empty, format, boundary, dependencies
        for inp in form_info['inputs']:
            name = inp['name']
            field_type = inp['type']
            required = inp['required']
            # Valid input
            cases.append({
                'field': name,
                'type': field_type,
                'scenario': 'valid',
                'input': 'valid_value',
                'expected': 'Accepted' if required else 'Accepted (optional)'
            })
            # Empty input
            cases.append({
                'field': name,
                'type': field_type,
                'scenario': 'empty',
                'input': '',
                'expected': 'Error: Required' if required else 'Accepted (optional)'
            })
            # Invalid input (by type)
            if field_type == 'email':
                cases.append({'field': name, 'type': field_type, 'scenario': 'invalid', 'input': 'not-an-email', 'expected': 'Error: Invalid email'})
            if field_type == 'password':
                cases.append({'field': name, 'type': field_type, 'scenario': 'weak', 'input': '123', 'expected': 'Error: Weak password'})
            if field_type == 'number':
                cases.append({'field': name, 'type': field_type, 'scenario': 'negative', 'input': '-1', 'expected': 'Error: Negative not allowed'})
                cases.append({'field': name, 'type': field_type, 'scenario': 'large', 'input': '9999999999', 'expected': 'Accepted or Error: Exceeds max'})
            # Boundary
            cases.append({'field': name, 'type': field_type, 'scenario': 'max_length', 'input': 'A'*256, 'expected': 'Error: Exceeds max length'})
            # Special characters
            cases.append({'field': name, 'type': field_type, 'scenario': 'special_chars', 'input': '!@#$%^&*()', 'expected': 'Accepted or Error: Special chars'})
        # Field dependencies (e.g., confirm password)
        field_names = [inp['name'] for inp in form_info['inputs']]
        if 'password' in field_names and 'confirm_password' in field_names:
            cases.append({'field': 'confirm_password', 'type': 'password', 'scenario': 'mismatch', 'input': 'different', 'expected': 'Error: Passwords do not match'})
        return cases

    def generate_test_cases(self, elements: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generate detailed test cases based on detected elements, with exhaustive form logic
        """
        test_cases = []
        
        # Navigation test cases
        test_cases.append({
            "name": "Page Navigation Test",
            "type": "functional",
            "description": "Verify that the page loads correctly and all navigation elements are accessible",
            "steps": [
                "Open the website URL",
                "Wait for page to fully load",
                "Verify page title is present",
                "Check that main navigation menu is visible",
                "Verify page content is displayed properly"
            ],
            "expected_result": "Page loads successfully with all elements visible and accessible",
            "priority": "high"
        })
        
        # Enhanced form test cases
        for i, form in enumerate(elements.get("forms", [])):
            spell_issues = self._spell_and_label_check(form)
            form_cases = self._generate_form_test_cases(form)
            test_cases.append({
                "name": f"Form Analysis: {form.get('form_type', 'generic').title()} Form {i+1}",
                "type": "functional",
                "description": f"Exhaustive test cases for {form.get('form_type', 'generic')} form.",
                "steps": [f"Test scenario: {c['scenario']} for field '{c['field']}' (type: {c['type']})" for c in form_cases],
                "expected_result": f"All scenarios handled correctly. Issues: {'; '.join(spell_issues) if spell_issues else 'None'}",
                "priority": "high",
                "issues": spell_issues,
                "form_cases": form_cases
            })
        
        # Link test cases
        for i, link in enumerate(elements.get("links", [])[:10]):  # Limit to first 10 links
            test_case = {
                "name": f"Link Validation Test {i+1}",
                "type": "functional",
                "description": f"Test link functionality: {link.get('text', 'Unknown')} -> {link.get('href', '')}",
                "steps": [
                    "Locate the link on the page",
                    "Verify link text is visible and readable",
                    "Click on the link",
                    "Wait for navigation to complete",
                    "Verify navigation to correct URL",
                    "Check if target page loads successfully",
                    "Verify target page content is relevant"
                ],
                "expected_result": "Link navigates to correct URL and target page loads successfully",
                "priority": "medium"
            }
            test_cases.append(test_case)
        
        # Image test cases
        for i, img in enumerate(elements.get("images", [])[:5]):  # Limit to first 5 images
            test_case = {
                "name": f"Image Validation Test {i+1}",
                "type": "ui",
                "description": f"Test image loading and display: {img.get('src', 'Unknown')}",
                "steps": [
                    "Locate the image on the page",
                    "Check if image loads without errors",
                    "Verify image is displayed at correct size",
                    "Check if alt text is present and meaningful",
                    "Verify image is not broken or missing"
                ],
                "expected_result": "Image loads correctly, displays properly, and has appropriate alt text",
                "priority": "low"
            }
            test_cases.append(test_case)
        
        # Button test cases
        for i, button in enumerate(elements.get("buttons", [])[:5]):  # Limit to first 5 buttons
            test_case = {
                "name": f"Button Interaction Test {i+1}",
                "type": "functional",
                "description": f"Test button functionality: {button.get('text', 'Unknown')}",
                "steps": [
                    "Locate the button on the page",
                    "Verify button text is visible and readable",
                    "Check if button is clickable (not disabled)",
                    "Click on the button",
                    "Wait for any action to complete",
                    "Verify expected action occurs",
                    "Check for any error messages or feedback"
                ],
                "expected_result": "Button responds to clicks and performs expected action",
                "priority": "medium"
            }
            test_cases.append(test_case)
        
        # Responsive design test cases
        test_cases.append({
            "name": "Responsive Design Test",
            "type": "ui",
            "description": "Test website responsiveness across different screen sizes",
            "steps": [
                "Test page on desktop viewport (1920x1080)",
                "Test page on tablet viewport (768x1024)",
                "Test page on mobile viewport (375x667)",
                "Verify layout adapts to different screen sizes",
                "Check that all elements remain accessible",
                "Verify navigation works on all screen sizes"
            ],
            "expected_result": "Website displays properly and remains functional across all tested screen sizes",
            "priority": "high"
        })
        
        # Performance test cases
        test_cases.append({
            "name": "Page Load Performance Test",
            "type": "performance",
            "description": "Test page loading performance and responsiveness",
            "steps": [
                "Measure initial page load time",
                "Check for any loading spinners or indicators",
                "Verify all critical content loads within acceptable time",
                "Test page responsiveness during loading",
                "Check for any performance issues or delays"
            ],
            "expected_result": "Page loads within acceptable time limits and provides good user experience",
            "priority": "medium"
        })
        
        # Accessibility test cases
        test_cases.append({
            "name": "Basic Accessibility Test",
            "type": "ui",
            "description": "Test basic accessibility features of the website",
            "steps": [
                "Check if all images have alt text",
                "Verify proper heading hierarchy (h1, h2, h3, etc.)",
                "Test keyboard navigation",
                "Check color contrast for text readability",
                "Verify form labels are properly associated"
            ],
            "expected_result": "Website meets basic accessibility requirements",
            "priority": "medium"
        })
        
        # Content validation test cases
        test_cases.append({
            "name": "Content Validation Test",
            "type": "functional",
            "description": "Verify that page content is accurate and up-to-date",
            "steps": [
                "Check page title and meta description",
                "Verify main content is present and relevant",
                "Check for any broken or outdated information",
                "Verify contact information is current",
                "Check for any spelling or grammar errors"
            ],
            "expected_result": "Page content is accurate, relevant, and free of obvious errors",
            "priority": "low"
        })
        
        # Security test cases
        test_cases.append({
            "name": "Comprehensive Security Test",
            "type": "security",
            "description": "Test comprehensive security aspects including XSS, SQL injection, CSRF, authentication, and input validation",
            "steps": [
                "Check HTTPS/SSL implementation",
                "Verify security headers (X-Frame-Options, CSP, HSTS, etc.)",
                "Test for XSS vulnerabilities in all input fields",
                "Test for SQL injection vulnerabilities",
                "Check CSRF protection mechanisms",
                "Test authentication bypass attempts",
                "Validate input sanitization and validation",
                "Check for sensitive data exposure",
                "Test SSL/TLS configuration",
                "Verify secure session management"
            ],
            "expected_result": "All security measures properly implemented with no vulnerabilities detected",
            "priority": "high"
        })
        
        # XSS Protection test cases
        test_cases.append({
            "name": "XSS Vulnerability Test",
            "type": "security",
            "description": "Test for Cross-Site Scripting (XSS) vulnerabilities in all input fields",
            "steps": [
                "Identify all text input fields on the page",
                "Test with script injection payloads",
                "Test with event handler injection",
                "Test with JavaScript protocol injection",
                "Test with HTML entity encoding bypass",
                "Verify input sanitization is working",
                "Check for reflected XSS vulnerabilities",
                "Test stored XSS if applicable"
            ],
            "expected_result": "All XSS payloads are properly sanitized and no script execution occurs",
            "priority": "high"
        })
        
        # SQL Injection test cases
        test_cases.append({
            "name": "SQL Injection Test",
            "type": "security",
            "description": "Test for SQL injection vulnerabilities in database-connected forms",
            "steps": [
                "Identify forms that interact with databases",
                "Test with SQL injection payloads",
                "Test with UNION-based attacks",
                "Test with boolean-based attacks",
                "Test with time-based attacks",
                "Check for SQL error messages in responses",
                "Verify parameterized queries are used",
                "Test input validation and sanitization"
            ],
            "expected_result": "All SQL injection attempts are blocked and no database errors are exposed",
            "priority": "high"
        })
        
        # CSRF Protection test cases
        test_cases.append({
            "name": "CSRF Protection Test",
            "type": "security",
            "description": "Test Cross-Site Request Forgery protection mechanisms",
            "steps": [
                "Check for CSRF tokens in forms",
                "Verify tokens are unique per session",
                "Test token validation on form submission",
                "Check for SameSite cookie attributes",
                "Verify proper token generation",
                "Test token expiration handling",
                "Check for double-submit cookie pattern"
            ],
            "expected_result": "CSRF protection is properly implemented with valid tokens",
            "priority": "high"
        })
        
        # Authentication Security test cases
        test_cases.append({
            "name": "Authentication Security Test",
            "type": "security",
            "description": "Test authentication mechanisms for security vulnerabilities",
            "steps": [
                "Test common username/password combinations",
                "Test authentication bypass attempts",
                "Check for brute force protection",
                "Test session management security",
                "Verify password strength requirements",
                "Test account lockout mechanisms",
                "Check for secure password reset",
                "Test multi-factor authentication if present"
            ],
            "expected_result": "Authentication is secure with proper protection against common attacks",
            "priority": "high"
        })
        
        # Input Validation test cases
        test_cases.append({
            "name": "Input Validation Security Test",
            "type": "security",
            "description": "Test input validation and sanitization for security",
            "steps": [
                "Test with malicious input payloads",
                "Test with oversized inputs",
                "Test with special characters",
                "Test with Unicode injection",
                "Test with null byte injection",
                "Verify client-side and server-side validation",
                "Check for proper error handling",
                "Test input length restrictions"
            ],
            "expected_result": "All inputs are properly validated and sanitized",
            "priority": "medium"
        })
        
        # Security Headers test cases
        test_cases.append({
            "name": "Security Headers Test",
            "type": "security",
            "description": "Test for proper security headers implementation",
            "steps": [
                "Check for X-Frame-Options header",
                "Check for X-Content-Type-Options header",
                "Check for X-XSS-Protection header",
                "Check for Strict-Transport-Security header",
                "Check for Content-Security-Policy header",
                "Check for Referrer-Policy header",
                "Check for Permissions-Policy header",
                "Verify header values are properly set"
            ],
            "expected_result": "All recommended security headers are properly configured",
            "priority": "medium"
        })
        
        # Sensitive Data Exposure test cases
        test_cases.append({
            "name": "Sensitive Data Exposure Test",
            "type": "security",
            "description": "Test for exposure of sensitive information",
            "steps": [
                "Check page source for sensitive data",
                "Check for API keys in client-side code",
                "Check for database credentials exposure",
                "Check for internal system information",
                "Check for debug information exposure",
                "Check for error messages with sensitive data",
                "Verify proper data handling practices"
            ],
            "expected_result": "No sensitive data is exposed in client-side code or responses",
            "priority": "high"
        })
        
        # SSL/TLS Security test cases
        test_cases.append({
            "name": "SSL/TLS Security Test",
            "type": "security",
            "description": "Test SSL/TLS configuration and certificate security",
            "steps": [
                "Verify HTTPS is properly implemented",
                "Check SSL certificate validity",
                "Test for weak cipher suites",
                "Check for proper certificate chain",
                "Test for certificate transparency",
                "Verify secure cookie settings",
                "Check for HSTS implementation"
            ],
            "expected_result": "SSL/TLS is properly configured with strong security settings",
            "priority": "high"
        })
        
        return test_cases
    
    def analyze_responsiveness(self, screenshots: Dict[str, str]) -> Dict[str, Any]:
        """
        Analyze responsiveness across different screen sizes
        
        Args:
            screenshots (Dict): Dictionary of screen size -> screenshot path
            
        Returns:
            Dict containing responsiveness analysis
        """
        results = {
            "status": "PASS",
            "breakpoints_tested": len(screenshots),
            "issues": [],
            "recommendations": []
        }
        
        try:
            # Basic analysis - in a real implementation, you'd use computer vision
            # to detect layout issues, overlapping elements, etc.
            
            for breakpoint, screenshot_path in screenshots.items():
                try:
                    with Image.open(screenshot_path) as img:
                        width, height = img.size
                        
                        # Basic checks
                        if width < 320:
                            results["issues"].append(f"Screen width too small for {breakpoint}")
                        
                        if height < 480:
                            results["issues"].append(f"Screen height too small for {breakpoint}")
                            
                except Exception as e:
                    results["issues"].append(f"Could not analyze {breakpoint}: {str(e)}")
            
            if results["issues"]:
                results["status"] = "FAIL"
                results["details"] = f"Found {len(results['issues'])} responsiveness issues"
            else:
                results["details"] = "All breakpoints tested successfully"
                
        except Exception as e:
            results["status"] = "ERROR"
            results["details"] = f"Responsiveness analysis error: {str(e)}"
            
        return results 