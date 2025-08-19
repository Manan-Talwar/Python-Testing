"""
Configuration management for the automation project
"""

import os
import json
from typing import Dict, Any

class Config:
    """Configuration manager for the automation project"""
    
    def __init__(self):
        self.config_file = "config.json"
        self.default_config = {
            "browser": {
                "headless": False,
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
                "spell_check": True,
                "content_analysis": True,
                "element_detection": True
            },
            "reporting": {
                "generate_html": True,
                "generate_json": True,
                "include_screenshots": True,
                "include_test_code": True
            }
        }
        self.config = self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file or create default"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                pass
        
        # Create default config file
        self.save_config(self.default_config)
        return self.default_config
    
    def save_config(self, config: Dict[str, Any]):
        """Save configuration to file"""
        with open(self.config_file, 'w') as f:
            json.dump(config, f, indent=2)
    
    def get(self, key: str, default=None):
        """Get configuration value by key"""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any):
        """Set configuration value by key"""
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
        self.save_config(self.config)
    
    def get_browser_config(self) -> Dict[str, Any]:
        """Get browser configuration"""
        return self.get('browser', {})
    
    def get_testing_config(self) -> Dict[str, Any]:
        """Get testing configuration"""
        return self.get('testing', {})
    
    def get_ai_config(self) -> Dict[str, Any]:
        """Get AI configuration"""
        return self.get('ai', {})
    
    def get_reporting_config(self) -> Dict[str, Any]:
        """Get reporting configuration"""
        return self.get('reporting', {}) 