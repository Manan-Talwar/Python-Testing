"""
HTML Report Generator for Automation Testing
Creates beautiful, comprehensive HTML reports from test results
"""

import os
import json
import base64
import traceback
from datetime import datetime
from typing import Dict, Any, List

class HTMLReporter:
    """Generate comprehensive HTML reports with test cases and screenshots"""
    
    def __init__(self):
        self.screenshots = []
    
    def save_html_report(self, results: Dict[str, Any], output_path: str, title: str = "Test Report"):
        """Save HTML report with detailed test cases and screenshots"""
        try:
            # Ensure directory exists
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # Generate HTML content
            html_content = self._generate_detailed_html_report(results, title)
            
            # Save to file
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
                
            print(f"Detailed HTML report saved: {output_path}")
            
        except Exception as e:
            print(f"Failed to save detailed HTML report: {str(e)}")
            print(f"Traceback: {traceback.format_exc()}")
    
    def _generate_detailed_html_report(self, results: Dict[str, Any], title: str) -> str:
        """Generate detailed HTML report with test cases and screenshots"""
        
        # Extract test cases from content analysis
        test_cases = []
        content_analysis = results.get('content_analysis', {})
        if content_analysis and isinstance(content_analysis, dict):
            test_cases = content_analysis.get('test_cases', [])
        
        # Get screenshots
        screenshots = self._get_screenshots_from_results(results)
        
        # Generate test case details
        test_case_details = self._generate_test_case_details(test_cases, screenshots)
        
        # Generate summary statistics
        summary_stats = self._generate_summary_statistics(results)
        
        # Generate detailed results
        detailed_results = self._generate_detailed_results(results)
        
        # Generate screenshots section
        screenshots_section = self._generate_screenshots_section(screenshots)
        
        # Generate test code section
        test_code_section = self._generate_test_code_section(results.get('test_code', {}))
        
        html_template = self._get_detailed_html_template()
        
        return html_template.format(
            title=title,
            timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            summary_stats=summary_stats,
            detailed_results=detailed_results,
            test_case_details=test_case_details,
            screenshots_section=screenshots_section,
            test_code_section=test_code_section
        )
    
    def _get_screenshots_from_results(self, results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract screenshots from results"""
        screenshots = []
        
        # Look for screenshot results in various test categories
        screenshot_categories = [
            'initial_screenshot',
            'dashboard_screenshot',
            'responsive_testing',
            'navigation_testing'
        ]
        
        for category in screenshot_categories:
            if category in results and isinstance(results[category], dict):
                screenshot_result = results[category]
                if screenshot_result.get('status') == 'PASS' and 'path' in screenshot_result:
                    screenshots.append({
                        'name': category.replace('_', ' ').title(),
                        'path': screenshot_result['path'],
                        'details': screenshot_result.get('details', ''),
                        'category': category
                    })
        
        # Also check for screenshots in responsive testing
        responsive_testing = results.get('responsive_testing', {})
        if responsive_testing and isinstance(responsive_testing, dict):
            responsive_screenshots = responsive_testing.get('screenshots', {})
            if isinstance(responsive_screenshots, dict):
                for name, path in responsive_screenshots.items():
                    screenshots.append({
                        'name': f"Responsive - {name.title()}",
                        'path': path,
                        'details': f'Responsive design test for {name} viewport',
                        'category': 'responsive'
                    })
        
        return screenshots
    
    def _generate_test_case_details(self, test_cases: List[Dict], screenshots: List[Dict]) -> str:
        """Generate detailed test case section"""
        if not test_cases:
            return '<div class="test-cases"><h3>No test cases generated</h3></div>'
        
        html = '<div class="test-cases">'
        html += '<h3>📋 Detailed Test Cases</h3>'
        html += '<div class="test-cases-grid">'
        
        for i, test_case in enumerate(test_cases[:20]):  # Limit to first 20 test cases
            html += '<div class="test-case-card">'
            html += f'<h4>Test Case {i+1}</h4>'
            
            # Test case details
            if isinstance(test_case, dict):
                test_name = test_case.get('name', f'Test Case {i+1}')
                test_description = test_case.get('description', 'No description available')
                test_type = test_case.get('type', 'General')
                test_priority = test_case.get('priority', 'Medium')
                
                html += f'<div class="test-case-header">'
                html += f'<h5>{test_name}</h5>'
                html += f'<span class="test-type {test_type.lower()}">{test_type}</span>'
                html += f'<span class="test-priority {test_priority.lower()}">{test_priority}</span>'
                html += '</div>'
                
                html += f'<p class="test-description">{test_description}</p>'
                
                # Add test steps if available
                test_steps = test_case.get('steps', [])
                if test_steps:
                    html += '<div class="test-steps">'
                    html += '<h6>Test Steps:</h6>'
                    html += '<ol>'
                    for step in test_steps:
                        html += f'<li>{step}</li>'
                    html += '</ol>'
                    html += '</div>'
                
                # Add expected results if available
                expected_result = test_case.get('expected_result', '')
                if expected_result:
                    html += f'<div class="expected-result">'
                    html += f'<h6>Expected Result:</h6>'
                    html += f'<p>{expected_result}</p>'
                    html += '</div>'
                
            else:
                html += f'<p>{str(test_case)}</p>'
            
            html += '</div>'
        
        html += '</div>'
        html += '</div>'
        
        return html
    
    def _generate_summary_statistics(self, results: Dict[str, Any]) -> str:
        """Generate summary statistics"""
        total_tests = 0
        passed_tests = 0
        failed_tests = 0
        skipped_tests = 0
        
        for key, value in results.items():
            if isinstance(value, dict) and 'status' in value:
                total_tests += 1
                status = value.get('status', 'UNKNOWN')
                if status == 'PASS':
                    passed_tests += 1
                elif status == 'FAIL':
                    failed_tests += 1
                elif status == 'SKIPPED':
                    skipped_tests += 1
        
        html = '<div class="summary-stats">'
        html += '<div class="stat-card">'
        html += f'<h3>{total_tests}</h3>'
        html += '<p>Total Tests</p>'
        html += '</div>'
        
        html += '<div class="stat-card pass">'
        html += f'<h3>{passed_tests}</h3>'
        html += '<p>Passed</p>'
        html += '</div>'
        
        html += '<div class="stat-card fail">'
        html += f'<h3>{failed_tests}</h3>'
        html += '<p>Failed</p>'
        html += '</div>'
        
        html += '<div class="stat-card skip">'
        html += f'<h3>{skipped_tests}</h3>'
        html += '<p>Skipped</p>'
        html += '</div>'
        html += '</div>'
        
        return html
    
    def _generate_detailed_results(self, results: Dict[str, Any]) -> str:
        """Generate detailed results section"""
        html = '<div class="detailed-results">'
        html += '<h3>🔍 Detailed Test Results</h3>'
        
        for category, result in results.items():
            if isinstance(result, dict) and 'status' in result:
                status = result.get('status', 'UNKNOWN')
                details = result.get('details', '')
                
                status_class = status.lower()
                status_icon = '✅' if status == 'PASS' else '❌' if status == 'FAIL' else '⚠️'
                
                html += f'<div class="result-item {status_class}">'
                html += f'<div class="result-header">'
                html += f'<h4>{category.replace("_", " ").title()}</h4>'
                html += f'<span class="status {status_class}">{status_icon} {status}</span>'
                html += '</div>'
                html += f'<p class="result-details">{details}</p>'
                
                # Add additional details if available
                if 'results' in result and isinstance(result['results'], dict):
                    html += '<div class="result-breakdown">'
                    for key, value in result['results'].items():
                        if key != 'errors':
                            html += f'<span class="breakdown-item">{key}: {value}</span>'
                    html += '</div>'
                
                # Add errors if any
                if 'results' in result and 'errors' in result['results']:
                    errors = result['results']['errors']
                    if errors:
                        html += '<div class="result-errors">'
                        html += '<h5>Errors:</h5>'
                        html += '<ul>'
                        for error in errors[:5]:  # Limit to first 5 errors
                            html += f'<li>{error}</li>'
                        html += '</ul>'
                        html += '</div>'
                
                html += '</div>'
        
        html += '</div>'
        return html
    
    def _generate_screenshots_section(self, screenshots: List[Dict]) -> str:
        """Generate screenshots section"""
        if not screenshots:
            return '<div class="screenshots"><h3>📸 Screenshots</h3><p>No screenshots available</p></div>'
        
        html = '<div class="screenshots">'
        html += '<h3>📸 Screenshots</h3>'
        html += '<div class="screenshots-grid">'
        
        for screenshot in screenshots:
            try:
                if os.path.exists(screenshot['path']):
                    # Convert screenshot to base64 for embedding
                    with open(screenshot['path'], 'rb') as img_file:
                        img_data = base64.b64encode(img_file.read()).decode('utf-8')
                    
                    html += '<div class="screenshot-item">'
                    html += f'<h4>{screenshot["name"]}</h4>'
                    html += f'<img src="data:image/png;base64,{img_data}" alt="{screenshot["name"]}" />'
                    html += f'<p class="screenshot-details">{screenshot["details"]}</p>'
                    html += '</div>'
                else:
                    html += '<div class="screenshot-item missing">'
                    html += f'<h4>{screenshot["name"]}</h4>'
                    html += '<p>Screenshot file not found</p>'
                    html += '</div>'
            except Exception as e:
                html += '<div class="screenshot-item error">'
                html += f'<h4>{screenshot["name"]}</h4>'
                html += f'<p>Error loading screenshot: {str(e)}</p>'
                html += '</div>'
        
        html += '</div>'
        html += '</div>'
        
        return html
    
    def _generate_test_code_section(self, test_code_result: Dict) -> str:
        """Generate test code section"""
        html = '<div class="test-code">'
        html += '<h3>💻 Generated Test Code</h3>'
        
        if test_code_result.get('status') == 'PASS':
            path = test_code_result.get('path', '')
            details = test_code_result.get('details', '')
            test_cases_count = test_code_result.get('test_cases_count', 0)
            
            html += f'<div class="test-code-info">'
            html += f'<p><strong>Status:</strong> ✅ Generated</p>'
            html += f'<p><strong>File:</strong> {path}</p>'
            html += f'<p><strong>Test Cases:</strong> {test_cases_count}</p>'
            html += f'<p><strong>Details:</strong> {details}</p>'
            html += '</div>'
            
            # Try to read and display the generated test code
            try:
                if os.path.exists(path):
                    with open(path, 'r', encoding='utf-8') as f:
                        code_content = f.read()
                    
                    html += '<div class="code-preview">'
                    html += '<h4>Generated Test Code Preview:</h4>'
                    html += f'<pre><code>{code_content[:1000]}...</code></pre>'
                    html += '</div>'
            except Exception as e:
                html += f'<p>Error reading test code: {str(e)}</p>'
        else:
            html += f'<p>Test code generation: {test_code_result.get("status", "Unknown")}</p>'
            html += f'<p>{test_code_result.get("details", "No details available")}</p>'
        
        html += '</div>'
        return html
    
    def _get_detailed_html_template(self) -> str:
        """Get detailed HTML template with enhanced styling"""
        return '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ 
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
            line-height: 1.6; 
            color: #333; 
            background: #f5f5f5; 
        }}
        .container {{ 
            max-width: 1400px; 
            margin: 0 auto; 
            padding: 20px; 
        }}
        .header {{ 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
            color: white; 
            padding: 30px; 
            border-radius: 10px; 
            margin-bottom: 30px; 
            text-align: center; 
        }}
        .header h1 {{ font-size: 2.5em; margin-bottom: 10px; }}
        .header p {{ font-size: 1.2em; opacity: 0.9; }}
        
        .summary-stats {{ 
            display: grid; 
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); 
            gap: 20px; 
            margin-bottom: 30px; 
        }}
        .stat-card {{ 
            background: white; 
            padding: 25px; 
            border-radius: 10px; 
            text-align: center; 
            box-shadow: 0 2px 10px rgba(0,0,0,0.1); 
            border-left: 4px solid #007bff; 
        }}
        .stat-card.pass {{ border-left-color: #28a745; }}
        .stat-card.fail {{ border-left-color: #dc3545; }}
        .stat-card.skip {{ border-left-color: #ffc107; }}
        .stat-card h3 {{ font-size: 2.5em; color: #333; margin-bottom: 10px; }}
        
        .detailed-results {{ 
            background: white; 
            padding: 25px; 
            border-radius: 10px; 
            margin-bottom: 30px; 
            box-shadow: 0 2px 10px rgba(0,0,0,0.1); 
        }}
        .result-item {{ 
            margin-bottom: 25px; 
            padding: 20px; 
            border-radius: 8px; 
            border-left: 4px solid #28a745; 
        }}
        .result-item.fail {{ border-left-color: #dc3545; background: #fff5f5; }}
        .result-item.skip {{ border-left-color: #ffc107; background: #fffbf0; }}
        .result-header {{ 
            display: flex; 
            justify-content: space-between; 
            align-items: center; 
            margin-bottom: 15px; 
        }}
        .status {{ 
            padding: 5px 15px; 
            border-radius: 20px; 
            font-weight: bold; 
            font-size: 0.9em; 
        }}
        .status.pass {{ background: #d4edda; color: #155724; }}
        .status.fail {{ background: #f8d7da; color: #721c24; }}
        .status.skip {{ background: #fff3cd; color: #856404; }}
        
        .test-cases {{ 
            background: white; 
            padding: 25px; 
            border-radius: 10px; 
            margin-bottom: 30px; 
            box-shadow: 0 2px 10px rgba(0,0,0,0.1); 
        }}
        .test-cases-grid {{ 
            display: grid; 
            grid-template-columns: repeat(auto-fit, minmax(400px, 1fr)); 
            gap: 20px; 
            margin-top: 20px; 
        }}
        .test-case-card {{ 
            background: #f8f9fa; 
            padding: 20px; 
            border-radius: 8px; 
            border: 1px solid #dee2e6; 
        }}
        .test-case-header {{ 
            display: flex; 
            justify-content: space-between; 
            align-items: center; 
            margin-bottom: 15px; 
        }}
        .test-type, .test-priority {{ 
            padding: 3px 8px; 
            border-radius: 12px; 
            font-size: 0.8em; 
            font-weight: bold; 
        }}
        .test-type.functional {{ background: #e3f2fd; color: #1976d2; }}
        .test-type.ui {{ background: #f3e5f5; color: #7b1fa2; }}
        .test-type.performance {{ background: #fff3e0; color: #f57c00; }}
        .test-priority.high {{ background: #ffebee; color: #c62828; }}
        .test-priority.medium {{ background: #fff3e0; color: #f57c00; }}
        .test-priority.low {{ background: #e8f5e8; color: #2e7d32; }}
        
        .screenshots {{ 
            background: white; 
            padding: 25px; 
            border-radius: 10px; 
            margin-bottom: 30px; 
            box-shadow: 0 2px 10px rgba(0,0,0,0.1); 
        }}
        .screenshots-grid {{ 
            display: grid; 
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); 
            gap: 20px; 
            margin-top: 20px; 
        }}
        .screenshot-item {{ 
            text-align: center; 
            background: #f8f9fa; 
            padding: 15px; 
            border-radius: 8px; 
        }}
        .screenshot-item img {{ 
            max-width: 100%; 
            height: auto; 
            border-radius: 8px; 
            box-shadow: 0 2px 10px rgba(0,0,0,0.1); 
        }}
        .screenshot-item h4 {{ margin: 10px 0; color: #666; }}
        
        .test-code {{ 
            background: white; 
            padding: 25px; 
            border-radius: 10px; 
            margin-bottom: 30px; 
            box-shadow: 0 2px 10px rgba(0,0,0,0.1); 
        }}
        .code-preview {{ margin-top: 20px; }}
        .code-preview pre {{ 
            background: #2d3748; 
            color: #e2e8f0; 
            padding: 15px; 
            border-radius: 5px; 
            overflow-x: auto; 
            font-size: 0.9em; 
        }}
        
        .result-breakdown {{ 
            display: flex; 
            flex-wrap: wrap; 
            gap: 10px; 
            margin-top: 15px; 
        }}
        .breakdown-item {{ 
            background: #e9ecef; 
            padding: 5px 10px; 
            border-radius: 15px; 
            font-size: 0.9em; 
        }}
        .result-errors {{ 
            margin-top: 15px; 
            padding: 15px; 
            background: #fff5f5; 
            border-radius: 5px; 
            border-left: 4px solid #dc3545; 
        }}
        .result-errors h5 {{ color: #721c24; margin-bottom: 10px; }}
        .result-errors ul {{ margin-left: 20px; }}
        
        .footer {{ 
            text-align: center; 
            padding: 20px; 
            color: #666; 
            font-size: 0.9em; 
        }}
        
        @media (max-width: 768px) {{ 
            .container {{ padding: 10px; }} 
            .header h1 {{ font-size: 2em; }} 
            .test-cases-grid {{ grid-template-columns: 1fr; }}
            .screenshots-grid {{ grid-template-columns: 1fr; }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔧 {title}</h1>
            <p>Comprehensive Test Report with Detailed Test Cases and Screenshots</p>
            <p>Generated on {timestamp}</p>
        </div>
        
        {summary_stats}
        
        {detailed_results}
        
        {test_case_details}
        
        {screenshots_section}
        
        {test_code_section}
        
        <div class="footer">
            <p>Generated by Hybrid-Model Automation Project</p>
            <p>Report generated on {timestamp}</p>
        </div>
    </div>
</body>
</html>''' 