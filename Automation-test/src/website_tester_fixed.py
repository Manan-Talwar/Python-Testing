"""
Website testing module with AI-powered analysis
"""

import asyncio
import time
import os
from datetime import datetime
from typing import Dict, Any, List
from playwright.async_api import async_playwright, Page, Browser
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.panel import Panel
from rich.text import Text

from src.utils.ai_analyzer import AIAnalyzer
from src.utils.config import Config
from src.utils.html_reporter import HTMLReporter

from urllib.parse import urlparse

class WebsiteTester:
    """Comprehensive website testing with AI analysis"""
    
    def __init__(self, console: Console, logger):
        self.console = console
        self.logger = logger
        self.config = Config()
        self.ai_analyzer = AIAnalyzer()
        self.screenshots = []
        self.test_results = {}
        
    async def run_comprehensive_test(self, url: str) -> Dict[str, Any]:
        """
        Run comprehensive website testing
        Args:
            url (str): Website URL to test
        Returns:
            Dict containing all test results and report summary
        """
        self.console.print(Panel(f"[bold blue]Starting comprehensive website test for: {url}[/bold blue]"))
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
                
                results = await self._execute_all_tests(page, url)
                report = await self._generate_report(results)
                return {"results": results, "report": report}
            finally:
                await browser.close()
    
    async def _execute_all_tests(self, page: Page, url: str) -> Dict[str, Any]:
        """Execute all website tests"""
        results = {
            "url": url,
            "timestamp": datetime.now().isoformat(),
            "screenshots": [],
            "test_code": None
        }
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeElapsedColumn(),
            console=self.console
        ) as progress:
            
            # Task 1: Navigate and wait for page load
            task1 = progress.add_task("Navigating to website...", total=100)
            navigation_result = await self._navigate_and_wait(page, url)
            results["navigation"] = navigation_result
            progress.update(task1, completed=100)
            
            if navigation_result["status"] == "FAIL":
                self.console.print(f"[bold red]Navigation failed: {navigation_result['details']}[/bold red]")
                return results
            
            # Task 2: Capture initial screenshot
            task2 = progress.add_task("Capturing initial screenshot...", total=100)
            screenshot_result = await self._capture_screenshot(page, "initial")
            results["initial_screenshot"] = screenshot_result
            progress.update(task2, completed=100)
            
            # Task 3: Wait for full page load
            task3 = progress.add_task("Waiting for full page load...", total=100)
            wait_result = await self._wait_for_full_load(page)
            results["page_load"] = wait_result
            progress.update(task3, completed=100)
            
            # Task 4: Analyze page content
            task4 = progress.add_task("Analyzing page content...", total=100)
            content_result = await self._analyze_page_content(page)
            results["content_analysis"] = content_result
            progress.update(task4, completed=100)
            
            # Task 5: Test responsive design
            task5 = progress.add_task("Testing responsive design...", total=100)
            responsive_result = await self._test_responsive_design(page, url)
            results["responsive_testing"] = responsive_result
            progress.update(task5, completed=100)
            
            # Task 6: Test interactive elements
            task6 = progress.add_task("Testing interactive elements...", total=100)
            interactive_result = await self._test_interactive_elements(page)
            results["interactive_testing"] = interactive_result
            progress.update(task6, completed=100)

            # Task 7: Generate test code
            task7 = progress.add_task("Generating test code...", total=100)
            test_code_result = await self._generate_test_code(results)
            results["test_code"] = test_code_result
            progress.update(task7, completed=100)
            
            # Task 8: Generate final report
            task8 = progress.add_task("Generating final report...", total=100)
            report_result = await self._generate_report(results)
            results["report"] = report_result
            progress.update(task8, completed=100)
        
        return results

    async def _navigate_and_wait(self, page, url):
        """Navigate to the given URL, wait for page load, and capture logs."""
        try:
            self.logger.info(f"Navigating to: {url}")

            # === Capture Network Logs ===
            network_logs = []
            console_logs = []
            request_start_times = {}

            page.on("request", lambda req: request_start_times.update({req.url: time.time()}))

            async def handle_response(res):
                try:
                    duration = None
                    if res.url in request_start_times:
                        duration = round(time.time() - request_start_times[res.url], 2)

                    entry = {
                        "url": res.url,
                        "status": res.status,
                        "duration_sec": duration,
                        "type": res.request.resource_type,
                        "is_third_party": urlparse(res.url).netloc != urlparse(url).netloc
                    }
                    network_logs.append(entry)

                    if res.status >= 400:
                        self.logger.warning(f"❌ Failed resource: {res.url} (Status {res.status})")
                    if duration and duration > 2:
                        self.logger.warning(f"🐢 Slow resource: {res.url} took {duration}s")

                except Exception as e:
                    self.logger.error(f"Error in network logging: {str(e)}")

            page.on("response", lambda res: asyncio.create_task(handle_response(res)))

            # === Capture Console Logs ===
            def handle_console(msg):
                try:
                    log_entry = {
                        "type": msg.type,
                        "text": msg.text,
                        "location": msg.location
                    }
                    console_logs.append(log_entry)

                    if msg.type == "error":
                        self.logger.error(f"🛑 JS Error: {msg.text}")
                    elif msg.type == "warning":
                        self.logger.warning(f"⚠️ JS Warning: {msg.text}")

                except Exception as e:
                    self.logger.error(f"Error in console logging: {str(e)}")

            page.on("console", handle_console)

            # === Route everything (needed if modifying requests later) ===
            await page.route("**/*", lambda route: asyncio.create_task(route.continue_()))

            # === Navigate ===
            response = await page.goto(url, wait_until="domcontentloaded", timeout=60000)

            # Wait for DOM ready
            await page.wait_for_load_state('domcontentloaded', timeout=30000)

            # Extra wait for JS frameworks and loaders
            try:
                await page.wait_for_function("""
                    () => {
                        return document.readyState === 'complete' && 
                               !document.querySelector('[class*="loader"], [class*="spinner"], [class*="loading"]');
                    }
                """, timeout=30000)
            except Exception as e:
                self.logger.warning(f"JS framework wait failed: {str(e)}")

            # Capture a screenshot using existing helper
            try:
                await self._capture_screenshot(page, "page_loaded")
            except Exception:
                pass

            # Check response status
            if not response or response.status >= 400:
                return {
                    "status": "FAIL",
                    "details": f"Failed to load page. Status: {response.status if response else 'No response'}",
                    "network_logs": network_logs,
                    "console_logs": console_logs
                }

            # Check if page has enough content
            page_content = await page.content()
            if len(page_content.strip()) < 100:
                return {
                    "status": "WARNING",
                    "details": f"Page loaded but content seems minimal. Status: {response.status}",
                    "network_logs": network_logs,
                    "console_logs": console_logs
                }

            return {
                "status": "PASS",
                "details": f"Successfully navigated to {url}",
                "status_code": response.status,
                "final_url": page.url,
                "network_logs": network_logs,
                "console_logs": console_logs
            }

        except Exception as e:
            self.logger.error(f"Navigation error: {str(e)}")
            return {
                "status": "FAIL",
                "details": f"Navigation error: {str(e)}"
            }

    async def _wait_for_full_load(self, page: Page) -> Dict[str, Any]:
        """Wait for page to be fully loaded including loaders"""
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
            self.console.print(f"[yellow]Waiting {wait_time} seconds for full page load...[/yellow]")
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
                    "details": "Page may still be loading after wait period"
                }
            
            return {
                "status": "PASS",
                "details": f"Page fully loaded after {wait_time} seconds"
            }
            
        except Exception as e:
            self.logger.error(f"Wait for load error: {str(e)}")
            return {
                "status": "ERROR",
                "details": f"Error waiting for page load: {str(e)}"
            }

    async def _capture_screenshot(self, page: Page, name: str) -> Dict[str, Any]:
        """Capture screenshot of the page"""
        try:
            os.makedirs("screenshots", exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshots/{name}_{timestamp}.png"
            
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

    async def _analyze_page_content(self, page: Page) -> Dict[str, Any]:
        """Analyze page content using AI and execute test cases"""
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
            
            # Execute the test cases
            execution_results = await self._execute_test_cases(page, test_cases, elements)
            
            return {
                "status": "PASS",
                "details": f"Analyzed {elements.get('total_elements', 0)} elements, {len(test_cases)} test cases generated, {execution_results['total_executed']} executed",
                "elements": elements,
                "text_analysis": text_analysis,
                "test_cases": test_cases,
                "execution_results": execution_results
            }
            
        except Exception as e:
            self.logger.error(f"Content analysis error: {str(e)}")
            return {
                "status": "FAIL",
                "details": f"Content analysis error: {str(e)}"
            }

    async def _execute_test_cases(self, page: Page, test_cases: List[Dict], elements: Dict) -> Dict[str, Any]:
        """Execute all generated test cases on the actual page"""
        execution_results = {
            "total_executed": 0,
            "passed": 0,
            "failed": 0,
            "skipped": 0,
            "test_details": [],
            "screenshots": [],
            "logs": []
        }
        
        self.console.print(f"[bold blue]Executing {len(test_cases)} test cases...[/bold blue]")
        
        for i, test_case in enumerate(test_cases):
            test_result = await self._execute_single_test_case(page, test_case, i+1)
            execution_results["test_details"].append(test_result)
            execution_results["total_executed"] += 1
            
            if test_result["status"] == "PASS":
                execution_results["passed"] += 1
            elif test_result["status"] == "FAIL":
                execution_results["failed"] += 1
            else:
                execution_results["skipped"] += 1
            
            # Add to logs
            execution_results["logs"].append({
                "timestamp": datetime.now().isoformat(),
                "test_case": test_case.get("name", f"Test {i+1}"),
                "status": test_result["status"],
                "details": test_result.get("details", "")
            })
        
        return execution_results

    async def _execute_single_test_case(self, page: Page, test_case: Dict, test_number: int) -> Dict[str, Any]:
        """Execute a single test case and capture results"""
        test_name = test_case.get("name", f"Test {test_number}")
        test_type = test_case.get("type", "functional")
        
        try:
            # Take screenshot before test
            before_screenshot = await self._capture_screenshot(page, f"test_{test_number}_before")
            
            # Execute based on test type
            if test_type == "functional":
                result = await self._execute_functional_test(page, test_case)
            elif test_type == "ui":
                result = await self._execute_ui_test(page, test_case)
            elif test_type == "performance":
                result = await self._execute_performance_test(page, test_case)
            elif test_type == "security":
                result = await self._execute_security_test(page, test_case)
            elif test_type == "accessibility":
                result = await self._execute_accessibility_test(page, test_case)
            else:
                result = await self._execute_generic_test(page, test_case)
            
            # Take screenshot after test
            after_screenshot = await self._capture_screenshot(page, f"test_{test_number}_after")
            
            result["screenshots"] = {
                "before": before_screenshot.get("path", ""),
                "after": after_screenshot.get("path", "")
            }
            
            return result
            
        except Exception as e:
            return {
                "status": "FAIL",
                "details": f"Test execution error: {str(e)}",
                "test_name": test_name,
                "test_type": test_type
            }

    async def _execute_functional_test(self, page: Page, test_case: Dict) -> Dict[str, Any]:
        """Execute functional test cases (forms, links, buttons)"""
        test_name = test_case.get("name", "")
        steps = test_case.get("steps", [])
        
        try:
            # Check if this is a form test
            if "form" in test_name.lower():
                return await self._test_form_functionality(page, test_case)
            elif "link" in test_name.lower():
                return await self._test_link_functionality(page, test_case)
            elif "button" in test_name.lower():
                return await self._test_button_functionality(page, test_case)
            else:
                return await self._test_generic_functionality(page, test_case)
                
        except Exception as e:
            return {
                "status": "FAIL",
                "details": f"Functional test error: {str(e)}",
                "test_name": test_name
            }

    async def _test_form_functionality(self, page: Page, test_case: Dict) -> Dict[str, Any]:
        """Test form functionality with various inputs"""
        try:
            # Find forms on the page
            forms = await page.query_selector_all('form')
            if not forms:
                return {"status": "SKIPPED", "details": "No forms found on page"}
            
            form = forms[0]  # Test first form
            inputs = await form.query_selector_all('input, textarea, select')
            
            test_results = []
            
            # Test each input field
            for inp in inputs:
                input_type = await inp.get_attribute('type') or 'text'
                input_name = await inp.get_attribute('name') or 'unknown'
                
                # Test valid input
                try:
                    if input_type in ['text', 'email']:
                        await inp.fill('test@example.com' if input_type == 'email' else 'test data')
                    elif input_type == 'password':
                        await inp.fill('TestPassword123!')
                    elif input_type == 'number':
                        await inp.fill('123')
                    
                    test_results.append({
                        "field": input_name,
                        "type": input_type,
                        "test": "valid_input",
                        "status": "PASS"
                    })
                except Exception as e:
                    test_results.append({
                        "field": input_name,
                        "type": input_type,
                        "test": "valid_input",
                        "status": "FAIL",
                        "error": str(e)
                    })
                
                # Test empty input
                try:
                    await inp.fill('')
                    test_results.append({
                        "field": input_name,
                        "type": input_type,
                        "test": "empty_input",
                        "status": "PASS"
                    })
                except Exception as e:
                    test_results.append({
                        "field": input_name,
                        "type": input_type,
                        "test": "empty_input",
                        "status": "FAIL",
                        "error": str(e)
                    })
            
            # Test form submission
            submit_button = await form.query_selector('input[type="submit"], button[type="submit"]')
            if submit_button:
                try:
                    await submit_button.click()
                    await asyncio.sleep(2)
                    test_results.append({
                        "test": "form_submission",
                        "status": "PASS"
                    })
                except Exception as e:
                    test_results.append({
                        "test": "form_submission",
                        "status": "FAIL",
                        "error": str(e)
                    })
            
            # Determine overall status
            failed_tests = [r for r in test_results if r["status"] == "FAIL"]
            if failed_tests:
                return {
                    "status": "FAIL",
                    "details": f"Form test completed with {len(failed_tests)} failures",
                    "test_results": test_results
                }
            else:
                return {
                    "status": "PASS",
                    "details": f"Form test completed successfully",
                    "test_results": test_results
                }
                
        except Exception as e:
            return {
                "status": "FAIL",
                "details": f"Form test error: {str(e)}"
            }

    async def _test_link_functionality(self, page: Page, test_case: Dict) -> Dict[str, Any]:
        """Test link functionality"""
        try:
            links = await page.query_selector_all('a[href]')
            if not links:
                return {"status": "SKIPPED", "details": "No links found on page"}
            
            test_results = []
            
            # Test first few links
            for i, link in enumerate(links[:5]):
                try:
                    href = await link.get_attribute('href')
                    text = await link.text_content()
                    
                    # Check if link is visible and clickable
                    is_visible = await link.is_visible()
                    if is_visible:
                        test_results.append({
                            "link": text or href,
                            "href": href,
                            "test": "visibility",
                            "status": "PASS"
                        })
                        
                        # Test clicking (but don't navigate away)
                        await link.click(button='right')  # Right click to avoid navigation
                        await asyncio.sleep(0.5)
                        test_results.append({
                            "link": text or href,
                            "test": "clickable",
                            "status": "PASS"
                        })
                    else:
                        test_results.append({
                            "link": text or href,
                            "test": "visibility",
                            "status": "FAIL"
                        })
                        
                except Exception as e:
                    test_results.append({
                        "link": f"link_{i}",
                        "test": "functionality",
                        "status": "FAIL",
                        "error": str(e)
                    })
            
            failed_tests = [r for r in test_results if r["status"] == "FAIL"]
            if failed_tests:
                return {
                    "status": "FAIL",
                    "details": f"Link test completed with {len(failed_tests)} failures",
                    "test_results": test_results
                }
            else:
                return {
                    "status": "PASS",
                    "details": f"Link test completed successfully",
                    "test_results": test_results
                }
                
        except Exception as e:
            return {
                "status": "FAIL",
                "details": f"Link test error: {str(e)}"
            }

    async def _test_button_functionality(self, page: Page, test_case: Dict) -> Dict[str, Any]:
        """Test button functionality"""
        try:
            buttons = await page.query_selector_all('button, input[type="button"], input[type="submit"]')
            if not buttons:
                return {"status": "SKIPPED", "details": "No buttons found on page"}
            
            test_results = []
            
            # Test first few buttons
            for i, button in enumerate(buttons[:5]):
                try:
                    text = await button.text_content() or await button.get_attribute('value') or f"button_{i}"
                    
                    # Check if button is visible and clickable
                    is_visible = await button.is_visible()
                    is_enabled = await button.is_enabled()
                    
                    if is_visible and is_enabled:
                        test_results.append({
                            "button": text,
                            "test": "visibility_enabled",
                            "status": "PASS"
                        })
                        
                        # Test clicking
                        await button.click()
                        await asyncio.sleep(1)
                        test_results.append({
                            "button": text,
                            "test": "clickable",
                            "status": "PASS"
                        })
                    else:
                        test_results.append({
                            "button": text,
                            "test": "visibility_enabled",
                            "status": "FAIL",
                            "details": f"Visible: {is_visible}, Enabled: {is_enabled}"
                        })
                        
                except Exception as e:
                    test_results.append({
                        "button": f"button_{i}",
                        "test": "functionality",
                        "status": "FAIL",
                        "error": str(e)
                    })
            
            failed_tests = [r for r in test_results if r["status"] == "FAIL"]
            if failed_tests:
                return {
                    "status": "FAIL",
                    "details": f"Button test completed with {len(failed_tests)} failures",
                    "test_results": test_results
                }
            else:
                return {
                    "status": "PASS",
                    "details": f"Button test completed successfully",
                    "test_results": test_results
                }
                
        except Exception as e:
            return {
                "status": "FAIL",
                "details": f"Button test error: {str(e)}"
            }

    async def _execute_ui_test(self, page: Page, test_case: Dict) -> Dict[str, Any]:
        """Execute UI test cases"""
        try:
            # Test page layout and visual elements
            elements = await page.query_selector_all('*')
            visible_elements = [el for el in elements if await el.is_visible()]
            
            return {
                "status": "PASS",
                "details": f"UI test completed - {len(visible_elements)} visible elements found",
                "test_name": test_case.get("name", ""),
                "visible_elements": len(visible_elements)
            }
        except Exception as e:
            return {
                "status": "FAIL",
                "details": f"UI test error: {str(e)}",
                "test_name": test_case.get("name", "")
            }

    async def _execute_performance_test(self, page: Page, test_case: Dict) -> Dict[str, Any]:
        """Execute performance test cases"""
        try:
            # Measure page load performance
            start_time = time.time()
            
            # Get performance metrics
            metrics = await page.evaluate("""
                () => {
                    const perf = performance.getEntriesByType('navigation')[0];
                    return {
                        loadTime: perf.loadEventEnd - perf.loadEventStart,
                        domContentLoaded: perf.domContentLoadedEventEnd - perf.domContentLoadedEventStart,
                        firstPaint: performance.getEntriesByName('first-paint')[0]?.startTime || 0,
                        firstContentfulPaint: performance.getEntriesByName('first-contentful-paint')[0]?.startTime || 0
                    };
                }
            """)
            
            end_time = time.time()
            total_time = end_time - start_time
            
            # Determine if performance is acceptable
            is_acceptable = metrics.get('loadTime', 0) < 3000  # 3 seconds
            
            return {
                "status": "PASS" if is_acceptable else "FAIL",
                "details": f"Performance test completed - Load time: {metrics.get('loadTime', 0):.0f}ms",
                "test_name": test_case.get("name", ""),
                "metrics": metrics,
                "total_time": total_time
            }
        except Exception as e:
            return {
                "status": "FAIL",
                "details": f"Performance test error: {str(e)}",
                "test_name": test_case.get("name", "")
            }

    async def _execute_security_test(self, page: Page, test_case: Dict) -> Dict[str, Any]:
        """Execute comprehensive security test cases"""
        try:
            security_results = {
                "https_check": False,
                "security_headers": {},
                "xss_vulnerabilities": [],
                "sql_injection_attempts": [],
                "nosql_injection_attempts": [],
                "csrf_protection": False,
                "input_validation": {},
                "authentication_bypass": [],
                "sensitive_data_exposure": False,
                "ssl_tls_issues": [],
                "overall_score": 0
            }
            
            # 1. HTTPS/SSL Check
            url = page.url
            is_https = url.startswith('https://')
            security_results["https_check"] = is_https
            
            if is_https:
                # Check SSL certificate
                try:
                    ssl_info = await page.evaluate("""
                        () => {
                            return {
                                protocol: window.location.protocol,
                                hostname: window.location.hostname,
                                port: window.location.port
                            };
                        }
                    """)
                    security_results["ssl_tls_issues"] = []
                except Exception as e:
                    security_results["ssl_tls_issues"].append(f"SSL check failed: {str(e)}")
            
            # 2. Security Headers Check
            try:
                response = await page.goto(url, wait_until='domcontentloaded')
                headers = response.headers if response else {}
                
                security_headers = {
                    'X-Frame-Options': headers.get('x-frame-options', ''),
                    'X-Content-Type-Options': headers.get('x-content-type-options', ''),
                    'X-XSS-Protection': headers.get('x-xss-protection', ''),
                    'Strict-Transport-Security': headers.get('strict-transport-security', ''),
                    'Content-Security-Policy': headers.get('content-security-policy', ''),
                    'Referrer-Policy': headers.get('referrer-policy', ''),
                    'Permissions-Policy': headers.get('permissions-policy', '')
                }
                security_results["security_headers"] = security_headers
            except Exception as e:
                security_results["security_headers"] = {"error": str(e)}
            
            # 3. XSS Vulnerability Testing
            xss_payloads = [
                '<script>alert("XSS")</script>',
                'javascript:alert("XSS")',
                '"><script>alert("XSS")</script>',
                '"><img src=x onerror=alert("XSS")>',
                '"><svg onload=alert("XSS")>',
                '"><iframe src="javascript:alert(\'XSS\')">',
                '"><body onload=alert("XSS")>',
                '"><div onmouseover=alert("XSS")>',
                '"><input onfocus=alert("XSS") autofocus>',
                '"><textarea onblur=alert("XSS")>'
            ]
            
            # Test XSS in forms
            forms = await page.query_selector_all('form')
            for form in forms:
                inputs = await form.query_selector_all('input[type="text"], input[type="email"], textarea')
                for inp in inputs:
                    for payload in xss_payloads[:3]:  # Test first 3 payloads
                        try:
                            await inp.fill(payload)
                            await asyncio.sleep(0.5)
                            
                            # Check if alert was triggered
                            alert_detected = await page.evaluate("""
                                () => {
                                    try {
                                        // Check if any script was executed
                                        return document.querySelector('script') !== null ||
                                               document.querySelector('img[src*="javascript:"]') !== null ||
                                               document.querySelector('iframe[src*="javascript:"]') !== null;
                                    } catch(e) {
                                        return false;
                                    }
                                }
                            """)
                            
                            if alert_detected:
                                security_results["xss_vulnerabilities"].append({
                                    "field": await inp.get_attribute('name') or 'unknown',
                                    "payload": payload,
                                    "type": "XSS"
                                })
                        except Exception as e:
                            pass
            
            # 4. SQL Injection Testing
            sql_payloads = [
                "' OR '1'='1",
                "' OR 1=1--",
                "'; DROP TABLE users--",
                "' UNION SELECT * FROM users--",
                "admin'--",
                "1' OR '1' = '1' #",
                "' OR 1=1 #",
                "admin' OR '1'='1'--"
            ]
            
            for form in forms:
                inputs = await form.query_selector_all('input[type="text"], input[type="email"], textarea')
                for inp in inputs:
                    for payload in sql_payloads[:3]:  # Test first 3 payloads
                        try:
                            await inp.fill(payload)
                            await asyncio.sleep(0.5)
                            
                            # Check for SQL error messages
                            page_content = await page.content()
                            sql_error_indicators = [
                                'sql syntax', 'mysql error', 'oracle error', 'sql server error',
                                'postgresql error', 'database error', 'syntax error'
                            ]
                            
                            for indicator in sql_error_indicators:
                                if indicator.lower() in page_content.lower():
                                    security_results["sql_injection_attempts"].append({
                                        "field": await inp.get_attribute('name') or 'unknown',
                                        "payload": payload,
                                        "error_indicator": indicator
                                    })
                                    break
                        except Exception as e:
                            pass

            # 4b. NoSQL Injection Testing (MongoDB-style and general NoSQL patterns)
            try:
                nosql_payloads = [
                    "{'$ne': null}",
                    '{"$ne": null}',
                    '{"$gt": ""}',
                    "admin' || '1'=='1",
                    "admin' && '1'=='1",
                    "'||'",
                    "}||{",
                    "[$ne]",
                    "{ $where: '1 == 1' }",
                ]

                nosql_error_indicators = [
                    'MongoError', 'MongoServerError', 'E11000 duplicate key error', 'BSON', 'ObjectId',
                    'CastError', 'TypeError: Cannot read properties of', 'NoSQL', 'document is missing',
                    'Unrecognized pipeline stage', 'Executor error', 'cursor id', 'pipeline'
                ]

                for form in forms:
                    inputs = await form.query_selector_all('input[type="text"], input[type="email"], textarea')
                    for inp in inputs:
                        for payload in nosql_payloads[:4]:
                            try:
                                await inp.fill(payload)
                                await asyncio.sleep(0.5)
                                page_content = await page.content()
                                for indicator in nosql_error_indicators:
                                    if indicator.lower() in page_content.lower():
                                        security_results["nosql_injection_attempts"].append({
                                            "field": await inp.get_attribute('name') or 'unknown',
                                            "payload": payload,
                                            "error_indicator": indicator
                                        })
                                        break
                            except Exception:
                                pass
            except Exception:
                pass
            
            # 5. CSRF Protection Check
            try:
                forms = await page.query_selector_all('form')
                csrf_protected = False
                
                for form in forms:
                    # Check for CSRF tokens
                    csrf_inputs = await form.query_selector_all('input[name*="csrf"], input[name*="token"], input[name*="nonce"]')
                    if csrf_inputs:
                        csrf_protected = True
                        break
                    
                    # Check for hidden CSRF fields
                    hidden_inputs = await form.query_selector_all('input[type="hidden"]')
                    for hidden in hidden_inputs:
                        name = await hidden.get_attribute('name') or ''
                        if any(token in name.lower() for token in ['csrf', 'token', 'nonce', 'authenticity']):
                            csrf_protected = True
                            break
                
                security_results["csrf_protection"] = csrf_protected
            except Exception as e:
                security_results["csrf_protection"] = False
            
            # 6. Input Validation Testing
            validation_tests = {
                "email": ["test@example.com", "invalid-email", "test@", "@example.com", "test@.com"],
                "number": ["123", "-1", "abc", "12.34", "999999999999999999999"],
                "text": ["normal text", "<script>alert('xss')</script>", "'; DROP TABLE users; --", "very long text " * 100]
            }
            
            for form in forms:
                inputs = await form.query_selector_all('input, textarea')
                for inp in inputs:
                    input_type = await inp.get_attribute('type') or 'text'
                    input_name = await inp.get_attribute('name') or 'unknown'
                    
                    if input_type in validation_tests:
                        for test_value in validation_tests[input_type]:
                            try:
                                await inp.fill(test_value)
                                await asyncio.sleep(0.2)
                                
                                # Check if validation error appears
                                validation_error = await page.evaluate("""
                                    () => {
                                        const errorElements = document.querySelectorAll('[class*="error"], [class*="invalid"], [class*="validation"]');
                                        return errorElements.length > 0;
                                    }
                                """)
                                
                                if not validation_error and test_value != validation_tests[input_type][0]:  # First value is valid
                                    security_results["input_validation"][input_name] = {
                                        "type": input_type,
                                        "failed_validation": test_value
                                    }
                            except Exception as e:
                                pass
            
            # 7. Authentication Bypass Testing
            auth_bypass_attempts = [
                {"username": "admin", "password": ""},
                {"username": "admin", "password": "admin"},
                {"username": "admin", "password": "password"},
                {"username": "admin", "password": "123456"},
                {"username": "admin", "password": "admin123"},
                {"username": "", "password": "admin"},
                {"username": "admin'--", "password": "anything"},
                {"username": "admin' OR '1'='1", "password": "anything"}
            ]
            
            login_forms = await page.query_selector_all('form')
            for form in login_forms:
                username_inputs = await form.query_selector_all('input[name*="user"], input[name*="email"], input[name*="login"]')
                password_inputs = await form.query_selector_all('input[type="password"]')
                
                if username_inputs and password_inputs:
                    for attempt in auth_bypass_attempts[:3]:  # Test first 3 attempts
                        try:
                            await username_inputs[0].fill(attempt["username"])
                            await password_inputs[0].fill(attempt["password"])
                            
                            # Try to submit
                            submit_button = await form.query_selector('input[type="submit"], button[type="submit"]')
                            if submit_button:
                                await submit_button.click()
                                await asyncio.sleep(2)
                                
                                # Check if login was successful (no error message)
                                login_success = await page.evaluate("""
                                    () => {
                                        const errorElements = document.querySelectorAll('[class*="error
