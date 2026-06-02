"""
Application Settings Manager
Persistent storage for user preferences and last used configurations
"""
import json
from pathlib import Path
from typing import Optional, Dict, Any


class AppSettings:
    """Manage application settings with automatic persistence"""

    SETTINGS_FILE = "app_settings.json"

    def __init__(self):
        self.settings_path = Path(self.SETTINGS_FILE)
        self.settings: Dict[str, Any] = self._load_settings()

    def _load_settings(self) -> Dict[str, Any]:
        """Load settings from file"""
        if not self.settings_path.exists():
            return self._get_defaults()

        try:
            with open(self.settings_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Warning: Failed to load settings: {e}")
            return self._get_defaults()

    def _get_defaults(self) -> Dict[str, Any]:
        """Get default settings"""
        return {
            'last_exam_template': None,
            'last_omr_design': None,
            'last_exam_template_dir': 'exam_templates',
            'last_omr_design_dir': '.',
            'auto_load_last_template': True,
            'auto_load_last_design': True,
            'window_geometry': None,
            'recent_templates': [],
            'recent_designs': [],
            'max_recent_items': 10,
        }

    def save(self):
        """Save settings to file"""
        try:
            with open(self.settings_path, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, indent=2)
        except Exception as e:
            print(f"Warning: Failed to save settings: {e}")

    def get(self, key: str, default: Any = None) -> Any:
        """Get a setting value"""
        return self.settings.get(key, default)

    def set(self, key: str, value: Any):
        """Set a setting value and save"""
        self.settings[key] = value
        self.save()

    # Convenience methods for common settings

    def get_last_exam_template(self) -> Optional[str]:
        """Get path to last used exam template"""
        return self.settings.get('last_exam_template')

    def set_last_exam_template(self, path: str):
        """Save last used exam template path"""
        self.settings['last_exam_template'] = str(path)
        self._add_to_recent('recent_templates', str(path))
        self.save()

    def get_last_omr_design(self) -> Optional[str]:
        """Get path to last used OMR design"""
        return self.settings.get('last_omr_design')

    def set_last_omr_design(self, path: str):
        """Save last used OMR design path"""
        self.settings['last_omr_design'] = str(path)
        self._add_to_recent('recent_designs', str(path))
        self.save()

    def should_auto_load_template(self) -> bool:
        """Check if should auto-load last template"""
        return self.settings.get('auto_load_last_template', True)

    def should_auto_load_design(self) -> bool:
        """Check if should auto-load last design"""
        return self.settings.get('auto_load_last_design', True)

    def _add_to_recent(self, list_key: str, item: str):
        """Add item to recent list (with max limit)"""
        recent = self.settings.get(list_key, [])

        # Remove if already exists
        if item in recent:
            recent.remove(item)

        # Add to front
        recent.insert(0, item)

        # Keep only max items
        max_items = self.settings.get('max_recent_items', 10)
        self.settings[list_key] = recent[:max_items]

    def get_recent_templates(self) -> list:
        """Get list of recent exam templates"""
        recent = self.settings.get('recent_templates', [])
        # Filter out non-existent files
        return [p for p in recent if Path(p).exists()]

    def get_recent_designs(self) -> list:
        """Get list of recent OMR designs"""
        recent = self.settings.get('recent_designs', [])
        # Filter out non-existent files
        return [p for p in recent if Path(p).exists()]

    def clear_recent(self):
        """Clear all recent items"""
        self.settings['recent_templates'] = []
        self.settings['recent_designs'] = []
        self.save()


# Global instance
_app_settings = None

def get_app_settings() -> AppSettings:
    """Get global app settings instance"""
    global _app_settings
    if _app_settings is None:
        _app_settings = AppSettings()
    return _app_settings
