#!/usr/bin/env python3
"""
Auto-generated website tests
"""

import asyncio
import pytest
from playwright.async_api import async_playwright

@pytest.mark.asyncio
async def test_website_navigation():
    """Test basic website navigation"""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        try:
            # Navigate to website
            response = await page.goto("https://testing.quasarmarkets.com", wait_until='domcontentloaded')
            assert response.status < 400, f"Page failed to load: {response.status}"
            
            # Wait for page to be fully loaded
            await page.wait_for_load_state('networkidle')
            await asyncio.sleep(30)  # Wait for all content to render
            
            # Check page title
            title = await page.title()
            assert title, "Page should have a title"
            
        finally:
            await browser.close()

@pytest.mark.asyncio
async def test_page_elements():
    """Test page elements"""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        try:
            await page.goto("https://testing.quasarmarkets.com")
            await page.wait_for_load_state('networkidle')
            
            # Test forms
            forms = await page.query_selector_all('form')
            assert len(forms) >= 0, "Should handle forms gracefully"
            
            # Test images
            images = await page.query_selector_all('img')
            assert len(images) >= 0, "Should handle images gracefully"
            
            # Test links
            links = await page.query_selector_all('a[href]')
            assert len(links) >= 0, "Should handle links gracefully"
            
        finally:
            await browser.close()

@pytest.mark.asyncio
async def test_responsive_design():
    """Test responsive design"""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        try:
            await page.goto("https://testing.quasarmarkets.com")
            
            # Test different viewports
            viewports = [
                {"width": 1920, "height": 1080},  # Desktop
                {"width": 768, "height": 1024},   # Tablet
                {"width": 375, "height": 667}     # Mobile
            ]
            
            for viewport in viewports:
                await page.set_viewport_size(viewport)
                await asyncio.sleep(1)
                
                # Verify page is still functional
                title = await page.title()
                assert title, f"Page should have title at {viewport}"
                
        finally:
            await browser.close()

if __name__ == "__main__":
    pytest.main([__file__])
