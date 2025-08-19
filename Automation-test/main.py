#!/usr/bin/env python3
"""
Hybrid-Model Automation Project
A comprehensive web testing automation tool with AI-powered analysis
"""

import sys
import os
import asyncio
from rich.console import Console
from rich.prompt import Prompt, Confirm
from rich.panel import Panel
from rich.text import Text
from rich.table import Table

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.website_tester import WebsiteTester
from src.webapp_tester import WebAppTester
from src.utils.logger import setup_logger
from src.utils.config import Config

class AutomationProject:
    def __init__(self):
        self.console = Console()
        self.logger = setup_logger()
        self.config = Config()

    def display_banner(self):
        """Display the project banner"""
        banner_text = Text()
        banner_text.append("🔧 ", style="bold blue")
        banner_text.append("HYBRID-MODEL AUTOMATION PROJECT", style="bold white on blue")
        banner_text.append(" 🔧", style="bold blue")
        
        subtitle = Text("AI-Powered Web Testing & Analysis Tool", style="italic cyan")
        self.console.print(Panel(banner_text, subtitle=subtitle, border_style="blue"))
        self.console.print()

    def display_menu(self):
        """Display the main menu options"""
        table = Table(title="[bold cyan]Select Your Testing Option[/bold cyan]", show_header=False)
        table.add_column("Option", style="bold yellow")
        table.add_column("Description", style="white")

        table.add_row("1", "🌐 Want to test Website")
        table.add_row("2", "📱 Want to test Web Application")
        table.add_row("3", "🚪 Exit")

        self.console.print(table)
        self.console.print()

    def get_user_choice(self):
        """Get user choice with validation"""
        while True:
            choice = Prompt.ask(
                "[bold green]Enter your choice[/bold green]",
                choices=["1", "2", "3"],
                default="1"
            )
            return choice

    def test_website(self):
        """Handle website testing option"""
        self.console.print(Panel("[bold green]🌐 Website Testing Mode[/bold green]", border_style="green"))
        
        url = Prompt.ask("[bold cyan]Enter the website URL[/bold cyan]")
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url

        self.console.print(f"[yellow]Testing website: {url}[/yellow]")
        tester = WebsiteTester(self.console, self.logger)

        try:
            results = asyncio.run(tester.run_comprehensive_test(url))
            self.display_test_results(results, "Website Test Results")
        except Exception as e:
            self.console.print(f"[bold red]Error during website testing: {str(e)}[/bold red]")
            self.logger.error(f"Website testing error: {str(e)}")

    def test_webapp(self):
        """Handle web application testing option"""
        self.console.print(Panel("[bold green]📱 Web Application Testing Mode[/bold green]", border_style="green"))
        
        app_url = Prompt.ask("[bold cyan]Enter the web application URL[/bold cyan]")
        if not app_url.startswith(('http://', 'https://')):
            app_url = 'https://' + app_url

        use_credentials = Confirm.ask("[bold yellow]Do you want to provide login credentials?[/bold yellow]")

        email = None
        password = None

        if use_credentials:
            email = Prompt.ask("[bold cyan]Enter email[/bold cyan]")
            password = Prompt.ask("[bold cyan]Enter password[/bold cyan]", password=True)

        self.console.print(f"[yellow]Testing web application: {app_url}[/yellow]")
        tester = WebAppTester(self.console, self.logger)

        try:
            results = asyncio.run(tester.run_comprehensive_test(app_url, email, password))
            self.display_test_results(results, "Web Application Test Results")
        except Exception as e:
            self.console.print(f"[bold red]Error during web app testing: {str(e)}[/bold red]")
            self.logger.error(f"Web app testing error: {str(e)}")

    def display_test_results(self, results, title):
        """Display test results in a formatted table"""
        self.console.print()
        self.console.print(Panel(f"[bold green]{title}[/bold green]", border_style="green"))

        # Handle new results structure
        test_results = results.get("results", results)
        report_info = results.get("report", {})

        # Only display table for real test result categories
        if isinstance(test_results, dict):
            table = Table(title="Test Results Summary")
            table.add_column("Test Category", style="bold cyan")
            table.add_column("Status", style="bold")
            table.add_column("Details", style="white")

            found = False
            for category, result in test_results.items():
                if isinstance(result, dict) and "status" in result:
                    found = True
                    status = result.get('status', 'UNKNOWN')
                    status_style = "bold green" if status == 'PASS' else "bold red"
                    status_text = "✅ PASS" if status == 'PASS' else "❌ FAIL"
                    table.add_row(
                        category,
                        Text(status_text, style=status_style),
                        str(result.get('details', ''))
                    )
            if found:
                self.console.print(table)
            else:
                self.console.print("[bold red]No detailed test results to display.[/bold red]")
        else:
            self.console.print("[bold red]No detailed test results to display.[/bold red]")

        # Show additional details if available
        if 'screenshots' in test_results:
            self.console.print(f"\n[bold yellow]📸 Screenshots saved: {len(test_results['screenshots'])}[/bold yellow]")

        if 'test_code' in test_results:
            self.console.print(f"\n[bold yellow]💻 Test code generated: {test_results['test_code']}[/bold yellow]")

        # Show HTML report information
        if 'html_path' in report_info and report_info['html_path']:
            self.console.print(f"\n[bold green]📊 HTML report generated: {report_info['html_path']}[/bold green]")
            self.console.print(f"[cyan]You can open this file in your browser to view the detailed report[/cyan]")

        # Show JSON report information
        if 'path' in report_info and report_info['path']:
            self.console.print(f"\n[bold green]📝 JSON report generated: {report_info['path']}[/bold green]")

        if 'details' in report_info:
            self.console.print(f"\n[bold blue]{report_info['details']}[/bold blue]")

    def run(self):
        """Main application loop"""
        try:
            self.display_banner()

            while True:
                self.display_menu()
                choice = self.get_user_choice()

                if choice == "1":
                    self.test_website()
                elif choice == "2":
                    self.test_webapp()
                elif choice == "3":
                    self.console.print("[bold green]Thank you for using the Hybrid-Model Automation Project! 👋[/bold green]")
                    break

                # Ask if user wants to continue
                if choice in ["1", "2"]:
                    continue_testing = Confirm.ask("\n[bold yellow]Would you like to run another test?[/bold yellow]")
                    if not continue_testing:
                        self.console.print("[bold green]Thank you for using the Hybrid-Model Automation Project! 👋[/bold green]")
                        break

        except KeyboardInterrupt:
            self.console.print("\n[bold yellow]Program interrupted by user. Exiting gracefully...[/bold yellow]")
        except Exception as e:
            self.console.print(f"[bold red]Unexpected error: {str(e)}[/bold red]")
            self.logger.error(f"Unexpected error in main: {str(e)}")
        finally:
            self.console.print("[bold blue]Goodbye! 🚀[/bold blue]")

if __name__ == "__main__":
    # Create necessary directories
    os.makedirs("logs", exist_ok=True)
    os.makedirs("screenshots", exist_ok=True)
    os.makedirs("reports", exist_ok=True)
    os.makedirs("test_code", exist_ok=True)

    # Run the application
    app = AutomationProject()
    app.run()
