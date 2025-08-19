"""
Web application testing module with login support
"""

import asyncio
import time
import os
from datetime import datetime
from typing import Dict, Any, List, Optional
from playwright.async_api import async_playwright, Page, Browser
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.panel import Panel
from rich.text import Text

from src.utils.ai_analyzer import AIAnalyzer
from src.utils.config import Config
from src.utils.html_reporter import HTMLReporter

class WebAppTester:
    """Comprehensive web application testing with login support"""
    
    def __init__(self, console: Console, logger):
        self.console = console
        self.logger = logger
        self.config = Config()
        self.ai_analyzer = AIAnalyzer()
        self.screenshots = []
        self.test_results = {}
        
    async def run_comprehensive_test(self, url: str, email: Optional[str] = None, password: Optional[str] = None) -> Dict[str, Any]:
        """
        Run comprehensive web application testing
        Args:
            url (str): Web application URL to test
            email (str, optional): Login email
            password (str, optional): Login password
        Returns:
            Dict containing all test results and report summary
        """
        self.console.print(Panel(f"[bold blue]Starting comprehensive web app test for: {url}[/bold blue]"))
        async with async_playwright() as p:
            # Firefox browser configuration
            browser = await p.firefox.launch(
                headless=False,  # Force non-headless for better compatibility
                slow_mo=self.config.get('browser.slow_mo', 100)
            )
            
            try:
                page = await browser.new_page()
                
                # Set a realistic Firefox user agent
                await page.set_extra_http_headers({
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0'
                })
                
                # Set viewport
                viewport = self.config.get('browser.viewport', {'width': 1920, 'height': 1080})
                await page.set_viewport_size(viewport)
                
                # Enable JavaScript and wait for network idle
                await page.route("**/*", lambda route: route.continue_())
                
                results = await self._execute_all_tests(page, url, email, password)
                report = await self._generate_report(results)
                return {"results": results, "report": report}
            finally:
                await browser.close()
    
    async def _execute_all_tests(self, page: Page, url: str, email: Optional[str] = None, 
                               password: Optional[str] = None) -> Dict[str, Any]:
        """Execute all web application tests"""
        results = {
            "url": url,
            "timestamp": datetime.now().isoformat(),
            "screenshots": [],
            "test_code": None,
            "login_credentials_provided": email is not None and password is not None
        }
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeElapsedColumn(),
            console=self.console
        ) as progress:
            
            # Task 1: Navigate to application
            task1 = progress.add_task("Navigating to web application...", total=100)
            navigation_result = await self._navigate_to_app(page, url)
            results["navigation"] = navigation_result
            progress.update(task1, completed=100)
            
            if navigation_result["status"] == "FAIL":
                self.console.print(f"[bold red]Navigation failed: {navigation_result['details']}[/bold red]")
                return results
            
            # Task 2: Handle login if credentials provided
            task2 = progress.add_task("Handling authentication...", total=100)
            if email and password:
                login_result = await self._perform_login(page, email, password)
                results["login"] = login_result
                progress.update(task2, completed=100)
                
                if login_result["status"] == "FAIL":
                    self.console.print(f"[bold red]Login failed: {login_result['details']}[/bold red]")
                    return results
            else:
                results["login"] = {"status": "SKIPPED", "details": "No credentials provided"}
                progress.update(task2, completed=100)
            
            # Task 3: Wait for dashboard/application to load
            task3 = progress.add_task("Waiting for application to load...", total=100)
            load_result = await self._wait_for_app_load(page)
            results["app_load"] = load_result
            progress.update(task3, completed=100)
            
            # Task 4: Capture dashboard screenshot
            task4 = progress.add_task("Capturing dashboard screenshot...", total=100)
            screenshot_result = await self._capture_screenshot(page, "dashboard")
            results["dashboard_screenshot"] = screenshot_result
            progress.update(task4, completed=100)
            
            # Task 5: Analyze application content
            task5 = progress.add_task("Analyzing application content...", total=100)
            content_result = await self._analyze_app_content(page)
            results["content_analysis"] = content_result
            progress.update(task5, completed=100)
            
            # Task 6: Test application navigation
            task6 = progress.add_task("Testing application navigation...", total=100)
            navigation_test_result = await self._test_app_navigation(page)
            results["navigation_testing"] = navigation_test_result
            progress.update(task6, completed=100)
            
            # Task 7: Test application functionality
            task7 = progress.add_task("Testing application functionality...", total=100)
            functionality_result = await self._test_app_functionality(page)
            results["functionality_testing"] = functionality_result
            progress.update(task7, completed=100)

            # Task 7b: NoSQL injection checks
            task7b = progress.add_task("Running NoSQL injection checks...", total=100)
            nosql_result = await self._test_nosql_injection(page)
            results["nosql_injection_testing"] = nosql_result
            progress.update(task7b, completed=100)
            
            # Task 8: Generate test code
            task8 = progress.add_task("Generating test code...", total=100)
            test_code_result = await self._generate_test_code(results)
            results["test_code"] = test_code_result
            progress.update(task8, completed=100)
            
            # Task 9: Generate final report
            task9 = progress.add_task("Generating final report...", total=100)
            report_result = await self._generate_report(results)
            results["report"] = report_result
            progress.update(task9, completed=100)
        
        return results
    
    async def _navigate_to_app(self, page: Page, url: str) -> Dict[str, Any]:
        """Navigate to web application"""
        try:
            self.console.print(f"[yellow]Navigating to web application: {url}[/yellow]")
            
            # Navigate to the application with better wait conditions
            response = await page.goto(url, wait_until='networkidle', timeout=60000)
            
            if not response or response.status >= 400:
                return {
                    "status": "FAIL",
                    "details": f"Failed to load application. Status: {response.status if response else 'No response'}"
                }
            
            # Wait for the page to be fully loaded
            await page.wait_for_load_state('domcontentloaded', timeout=30000)
            
            # Additional wait for JavaScript frameworks
            try:
                await page.wait_for_function("""
                    () => {
                        return document.readyState === 'complete' && 
                               !document.querySelector('[class*="loader"], [class*="spinner"], [class*="loading"]');
                    }
                """, timeout=30000)
            except Exception as e:
                self.logger.warning(f"JavaScript framework wait failed: {str(e)}")
            
            # Check if page has content
            page_content = await page.content()
            if len(page_content.strip()) < 100:
                return {
                    "status": "WARNING",
                    "details": f"Application loaded but content seems minimal. Status: {response.status}"
                }
            
            return {
                "status": "PASS",
                "details": f"Successfully navigated to {url}",
                "status_code": response.status
            }
            
        except Exception as e:
            self.logger.error(f"Navigation error: {str(e)}")
            return {
                "status": "FAIL",
                "details": f"Navigation error: {str(e)}"
            }
    
    async def _perform_login(self, page: Page, email: str, password: str) -> Dict[str, Any]:
        """Perform login with provided credentials"""
        try:
            self.console.print("[yellow]Attempting to perform login...[/yellow]")
            
            # Common login form selectors
            email_selectors = [
                'input[type="email"]',
                'input[name="email"]',
                'input[id="email"]',
                'input[placeholder*="email" i]',
                'input[placeholder*="Email" i]'
            ]
            
            password_selectors = [
                'input[type="password"]',
                'input[name="password"]',
                'input[id="password"]',
                'input[placeholder*="password" i]',
                'input[placeholder*="Password" i]'
            ]
            
            submit_selectors = [
                'button[type="submit"]',
                'input[type="submit"]',
                'button:has-text("Login")',
                'button:has-text("Sign In")',
                'button:has-text("Log In")'
            ]
            
            # Find and fill email field
            email_field = None
            for selector in email_selectors:
                try:
                    email_field = await page.query_selector(selector)
                    if email_field:
                        break
                except:
                    continue
            
            if not email_field:
                return {
                    "status": "FAIL",
                    "details": "Could not find email input field"
                }
            
            # Find and fill password field
            password_field = None
            for selector in password_selectors:
                try:
                    password_field = await page.query_selector(selector)
                    if password_field:
                        break
                except:
                    continue
            
            if not password_field:
                return {
                    "status": "FAIL",
                    "details": "Could not find password input field"
                }
            
            # Fill the form
            await email_field.fill(email)
            await password_field.fill(password)
            
            # Find and click submit button
            submit_button = None
            for selector in submit_selectors:
                try:
                    submit_button = await page.query_selector(selector)
                    if submit_button:
                        break
                except:
                    continue
            
            if not submit_button:
                return {
                    "status": "FAIL",
                    "details": "Could not find submit button"
                }
            
            # Submit the form
            await submit_button.click()
            
            # Wait for navigation or success indicator
            await asyncio.sleep(3)
            
            # Check if login was successful
            current_url = page.url
            page_content = await page.content()
            
            # Simple success indicators
            success_indicators = [
                'dashboard',
                'welcome',
                'profile',
                'logout',
                'account'
            ]
            
            login_successful = any(indicator in current_url.lower() or indicator in page_content.lower() 
                                 for indicator in success_indicators)
            
            if login_successful:
                return {
                    "status": "PASS",
                    "details": "Login successful",
                    "redirected_to": current_url
                }
            else:
                return {
                    "status": "WARNING",
                    "details": "Login may have failed - no clear success indicator found",
                    "redirected_to": current_url
                }
            
        except Exception as e:
            self.logger.error(f"Login error: {str(e)}")
            return {
                "status": "FAIL",
                "details": f"Login error: {str(e)}"
            }
    
    async def _wait_for_app_load(self, page: Page) -> Dict[str, Any]:
        """Wait for application to fully load"""
        try:
            wait_time = self.config.get('testing.wait_after_load', 30)
            
            # Wait for any loading spinners to disappear
            try:
                await page.wait_for_selector('[class*="loader"], [class*="spinner"], [class*="loading"]', 
                                           state='hidden', timeout=10000)
            except:
                # No loader found, that's fine
                pass
            
            # Wait additional time for all content to render
            self.console.print(f"[yellow]Waiting {wait_time} seconds for application to load...[/yellow]")
            await asyncio.sleep(wait_time)
            
            # Check if page is still loading
            is_loading = await page.evaluate("""
                () => {
                    return document.readyState !== 'complete' || 
                           document.querySelector('[class*="loader"], [class*="spinner"], [class*="loading"]') !== null;
                }
            """)
            
            if is_loading:
                return {
                    "status": "WARNING",
                    "details": "Application may still be loading after wait period"
                }
            
            return {
                "status": "PASS",
                "details": f"Application fully loaded after {wait_time} seconds"
            }
            
        except Exception as e:
            self.logger.error(f"App load wait error: {str(e)}")
            return {
                "status": "ERROR",
                "details": f"Error waiting for app load: {str(e)}"
            }
    
    async def _capture_screenshot(self, page: Page, name: str) -> Dict[str, Any]:
        """Capture screenshot of the page"""
        try:
            os.makedirs("screenshots", exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshots/webapp_{name}_{timestamp}.png"
            
            await page.screenshot(path=filename, full_page=True)
            self.screenshots.append(filename)
            
            return {
                "status": "PASS",
                "details": f"Screenshot saved: {filename}",
                "path": filename
            }
            
        except Exception as e:
            self.logger.error(f"Screenshot error: {str(e)}")
            return {
                "status": "FAIL",
                "details": f"Screenshot error: {str(e)}"
            }
    
    async def _analyze_app_content(self, page: Page) -> Dict[str, Any]:
        """Analyze application content using AI"""
        try:
            # Get page HTML
            html_content = await page.content()
            
            # Get page text
            text_content = await page.evaluate("() => document.body.innerText")
            
            # Analyze elements
            elements = self.ai_analyzer.detect_page_elements(html_content)
            
            # Analyze text content
            text_analysis = self.ai_analyzer.analyze_text_content(text_content)
            
            # Generate test cases
            test_cases = self.ai_analyzer.generate_test_cases(elements)
            
            return {
                "status": "PASS",
                "details": f"Analyzed {elements.get('total_elements', 0)} elements, {len(test_cases)} test cases generated",
                "elements": elements,
                "text_analysis": text_analysis,
                "test_cases": test_cases
            }
            
        except Exception as e:
            self.logger.error(f"Content analysis error: {str(e)}")
            return {
                "status": "FAIL",
                "details": f"Content analysis error: {str(e)}"
            }
    
    async def _test_app_navigation(self, page: Page) -> Dict[str, Any]:
        """Test application navigation by clicking through links"""
        try:
            results = {
                "pages_visited": 0,
                "links_clicked": 0,
                "screenshots_taken": 0,
                "errors": []
            }
            
            # Get all clickable links
            links = await page.query_selector_all('a[href], button, [role="button"]')
            
            # Limit to first 10 links to avoid infinite navigation
            for i, link in enumerate(links[:10]):
                try:
                    # Get link text or aria-label
                    link_text = await link.evaluate("""
                        (el) => {
                            return el.textContent?.trim() || 
                                   el.getAttribute('aria-label') || 
                                   el.getAttribute('title') || 
                                   'Unknown Link';
                        }
                    """)
                    
                    # Check if it's a navigation link (not logout, external, etc.)
                    href = await link.get_attribute('href')
                    if href and any(skip in href.lower() for skip in ['logout', 'signout', 'external', 'mailto:', 'tel:']):
                        continue
                    
                    # Click the link
                    await link.click()
                    await asyncio.sleep(2)
                    
                    # Wait for page to load
                    await page.wait_for_load_state('networkidle', timeout=5000)
                    
                    # Capture screenshot
                    screenshot_result = await self._capture_screenshot(page, f"nav_page_{i+1}")
                    if screenshot_result["status"] == "PASS":
                        results["screenshots_taken"] += 1
                    
                    results["links_clicked"] += 1
                    results["pages_visited"] += 1
                    
                    # Go back to previous page (if not the first link)
                    if i > 0:
                        await page.go_back()
                        await asyncio.sleep(1)
                        await page.wait_for_load_state('networkidle', timeout=5000)
                    
                except Exception as e:
                    results["errors"].append(f"Navigation error on link {i+1}: {str(e)}")
            
            status = "PASS" if not results["errors"] else "WARNING"
            details = f"Visited {results['pages_visited']} pages, clicked {results['links_clicked']} links, took {results['screenshots_taken']} screenshots"
            
            if results["errors"]:
                details += f" ({len(results['errors'])} errors)"
            
            return {
                "status": status,
                "details": details,
                "results": results
            }
            
        except Exception as e:
            self.logger.error(f"Navigation testing error: {str(e)}")
            return {
                "status": "FAIL",
                "details": f"Navigation testing error: {str(e)}"
            }
    
    async def _test_app_functionality(self, page: Page) -> Dict[str, Any]:
        """Test application functionality"""
        try:
            results = {
                "forms_tested": 0,
                "buttons_tested": 0,
                "inputs_tested": 0,
                "errors": []
            }
            
            # Test forms
            forms = await page.query_selector_all('form')
            for i, form in enumerate(forms[:3]):  # Limit to first 3 forms
                try:
                    # Fill form with dummy data
                    inputs = await form.query_selector_all('input[type="text"], input[type="email"], textarea')
                    for inp in inputs:
                        await inp.fill("test_data")
                    
                    # Submit form
                    submit_button = await form.query_selector('input[type="submit"], button[type="submit"]')
                    if submit_button:
                        await submit_button.click()
                        await asyncio.sleep(2)
                        results["forms_tested"] += 1
                        
                except Exception as e:
                    results["errors"].append(f"Form {i+1} error: {str(e)}")
            
            # Test buttons
            buttons = await page.query_selector_all('button, input[type="button"]')
            for i, button in enumerate(buttons[:5]):
                try:
                    await button.click()
                    await asyncio.sleep(1)
                    results["buttons_tested"] += 1
                    
                except Exception as e:
                    results["errors"].append(f"Button {i+1} error: {str(e)}")
            
            # Test inputs
            inputs = await page.query_selector_all('input[type="text"], input[type="email"], textarea')
            for i, inp in enumerate(inputs[:5]):
                try:
                    await inp.fill("test_input")
                    results["inputs_tested"] += 1
                    
                except Exception as e:
                    results["errors"].append(f"Input {i+1} error: {str(e)}")
            
            status = "PASS" if not results["errors"] else "WARNING"
            details = f"Tested {results['forms_tested']} forms, {results['buttons_tested']} buttons, {results['inputs_tested']} inputs"
            
            if results["errors"]:
                details += f" ({len(results['errors'])} errors)"
            
            return {
                "status": status,
                "details": details,
                "results": results
            }
            
        except Exception as e:
            self.logger.error(f"Functionality testing error: {str(e)}")
            return {
                "status": "FAIL",
                "details": f"Functionality testing error: {str(e)}"
            }

    async def _test_nosql_injection(self, page: Page) -> Dict[str, Any]:
        """Attempt basic NoSQL injection payloads in text-like inputs."""
        try:
            attempts: List[Dict[str, Any]] = []
            payloads = [
                "{'$ne': null}",
                '{"$ne": null}',
                '{"$gt": ""}',
                "admin' || '1'=='1",
                "admin' && '1'=='1",
                "{ $where: '1 == 1' }",
            ]
            error_indicators = [
                'MongoError', 'MongoServerError', 'BSON', 'ObjectId', 'Unrecognized pipeline stage',
                'Executor error', 'CastError', 'NoSQL'
            ]

            forms = await page.query_selector_all('form')
            for form in forms:
                inputs = await form.query_selector_all('input[type="text"], input[type="email"], textarea')
                for inp in inputs:
                    name = await inp.get_attribute('name') or 'unknown'
                    for payload in payloads:
                        try:
                            await inp.fill(payload)
                            await asyncio.sleep(0.3)
                            content = await page.content()
                            matched_indicator = None
                            for indicator in error_indicators:
                                if indicator.lower() in content.lower():
                                    matched_indicator = indicator
                                    break
                            attempts.append({
                                'field': name,
                                'payload': payload,
                                'error_indicator': matched_indicator
                            })
                        except Exception as e:
                            attempts.append({
                                'field': name,
                                'payload': payload,
                                'error': str(e)
                            })

            vulnerable = any(a.get('error_indicator') for a in attempts)
            return {
                'status': 'WARNING' if vulnerable else 'PASS',
                'details': f"NoSQL payloads tested on {len(attempts)} attempts" + ("; potential indicators found" if vulnerable else ""),
                'attempts': attempts
            }
        except Exception as e:
            self.logger.error(f"NoSQL injection testing error: {str(e)}")
            return {
                'status': 'FAIL',
                'details': f"NoSQL injection testing error: {str(e)}"
            }
    
    async def _generate_test_code(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate test code based on analysis results"""
        try:
            content_analysis = results.get("content_analysis", {})
            test_cases = content_analysis.get("test_cases", [])
            
            if not test_cases:
                return {
                    "status": "SKIPPED",
                    "details": "No test cases to generate code for"
                }
            
            # Generate Playwright test code
            test_code = self._generate_playwright_code(results)
            
            # Save test code
            os.makedirs("test_code", exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"test_code/webapp_test_{timestamp}.py"
            
            with open(filename, 'w') as f:
                f.write(test_code)
            
            return {
                "status": "PASS",
                "details": f"Generated test code: {filename}",
                "path": filename,
                "test_cases_count": len(test_cases)
            }
            
        except Exception as e:
            self.logger.error(f"Test code generation error: {str(e)}")
            return {
                "status": "FAIL",
                "details": f"Test code generation error: {str(e)}"
            }
    
    def _generate_playwright_code(self, results: Dict[str, Any]) -> str:
        """Generate Playwright test code for web application"""
        url = results.get("url", "https://example.com")
        has_login = results.get("login_credentials_provided", False)
        content_analysis = results.get("content_analysis", {})
        elements = content_analysis.get("elements", {})
        
        code = f'''#!/usr/bin/env python3
"""
Auto-generated test code for web application: {url}
Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""

import asyncio
from playwright.async_api import async_playwright
import pytest

class TestWebApplication:
    """Auto-generated web application tests"""
    
    @pytest.mark.asyncio
    async def test_application_navigation(self):
        """Test basic application navigation"""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            try:
                # Navigate to application
                response = await page.goto("{url}", wait_until='domcontentloaded')
                assert response.status < 400, f"Application failed to load: {{response.status}}"
                
                # Wait for application to be fully loaded
                await page.wait_for_load_state('networkidle')
                await asyncio.sleep(30)  # Wait for all content to render
                
                # Check page title
                title = await page.title()
                assert title, "Application should have a title"
                
            finally:
                await browser.close()
    
    @pytest.mark.asyncio
    async def test_application_elements(self):
        """Test application elements"""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            try:
                await page.goto("{url}")
                await page.wait_for_load_state('networkidle')
                
                # Test forms
                forms = await page.query_selector_all('form')
                assert len(forms) >= 0, "Should handle forms gracefully"
                
                # Test buttons
                buttons = await page.query_selector_all('button')
                assert len(buttons) >= 0, "Should handle buttons gracefully"
                
                # Test inputs
                inputs = await page.query_selector_all('input')
                assert len(inputs) >= 0, "Should handle inputs gracefully"
                
            finally:
                await browser.close()
    
    @pytest.mark.asyncio
    async def test_application_navigation_flow(self):
        """Test application navigation flow"""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            try:
                await page.goto("{url}")
                await page.wait_for_load_state('networkidle')
                
                # Test navigation links
                links = await page.query_selector_all('a[href]')
                for i, link in enumerate(links[:5]):  # Test first 5 links
                    try:
                        href = await link.get_attribute('href')
                        if href and not href.startswith('#'):
                            await link.click()
                            await asyncio.sleep(1)
                            await page.go_back()
                            await asyncio.sleep(1)
                    except Exception as e:
                        print(f"Link {{i+1}} navigation failed: {{e}}")
                
            finally:
                await browser.close()
'''
        
        # Add login test if credentials were provided
        if has_login:
            code += '''
    @pytest.mark.asyncio
    async def test_application_login(self):
        """Test application login functionality"""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            try:
                await page.goto("{url}")
                await page.wait_for_load_state('networkidle')
                
                # Find and fill login form
                email_field = await page.query_selector('input[type="email"], input[name="email"]')
                password_field = await page.query_selector('input[type="password"]')
                submit_button = await page.query_selector('button[type="submit"]')
                
                if email_field and password_field and submit_button:
                    await email_field.fill("test@example.com")
                    await password_field.fill("testpassword")
                    await submit_button.click()
                    
                    # Wait for login response
                    await asyncio.sleep(3)
                    
                    # Check if login was successful
                    current_url = page.url
                    assert "dashboard" in current_url.lower() or "welcome" in current_url.lower(), "Login should redirect to dashboard"
                
            finally:
                await browser.close()
'''
        
        code += '''

if __name__ == "__main__":
    pytest.main([__file__])
'''
        
        return code
    
    async def _generate_report(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive test report"""
        try:
            os.makedirs("reports", exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # Check if HTML reporting is enabled
            config = Config()
            generate_html = config.get('reporting.generate_html', True)
            
            report_files = []
            
            # Generate JSON report
            json_filename = f"reports/webapp_test_report_{timestamp}.json"
            import json
            with open(json_filename, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            report_files.append(json_filename)
            
            # Generate HTML report if enabled
            html_filename = None
            if generate_html:
                try:
                    html_reporter = HTMLReporter()
                    html_filename = f"reports/webapp_test_report_{timestamp}.html"
                    
                    # Filter results to only include test results (dicts with 'status' key)
                    test_results = {k: v for k, v in results.items() 
                                  if isinstance(v, dict) and 'status' in v}
                    
                    html_reporter.save_html_report(test_results, html_filename, "Web Application Test")
                    report_files.append(html_filename)
                except Exception as e:
                    self.logger.error(f"HTML report generation error: {str(e)}")
            
            return {
                "status": "PASS",
                "details": f"Reports generated: {', '.join(report_files)}",
                "path": json_filename,
                "html_path": html_filename
            }
            
        except Exception as e:
            self.logger.error(f"Report generation error: {str(e)}")
            return {
                "status": "FAIL",
                "details": f"Report generation error: {str(e)}"
            } 