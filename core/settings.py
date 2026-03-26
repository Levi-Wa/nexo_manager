"""
Менеджер настроек приложения
"""

import json
import os
from typing import Dict, Any
from pathlib import Path

class SettingsManager:
    """Управление настройками приложения"""
    
    DEFAULTS = {
        "items_folder": "",
        "pack_folder": "",
        "glyphs_folder": "",
        "model_template": "assets/{namespace}/models/{path}.json",
        "texture_template": "assets/{namespace}/textures/{path}.png",
        "geometry": "1800x1000",
        "theme": "dark",
        "render_mode": "auto",
        "texture_scale": 400,
        "show_log": False,
        "font_size": 10,
        "auto_save": True,
        "auto_backup": True,
        "recent_projects": [],
        "validate_on_save": True,
        "show_warnings": True,
    }
    
    def __init__(self, app_dir: str):
        self.app_dir = Path(app_dir)
        self.config_dir = self.app_dir / "config"
        self.config_file = self.config_dir / "settings.json"
        self.config_dir.mkdir(exist_ok=True)
        
    def load(self) -> Dict[str, Any]:
        """Загрузка настроек"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    saved = json.load(f)
                return {**self.DEFAULTS, **saved}
            except Exception as e:
                print(f"Settings load error: {e}")
        return self.DEFAULTS.copy()
        
    def save(self, settings: Dict[str, Any]) -> bool:
        """Сохранение настроек"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(settings, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Settings save error: {e}")
            return False
            
    def get(self, key: str, default: Any = None) -> Any:
        """Получить значение настройки"""
        settings = self.load()
        return settings.get(key, default)
        
    def set(self, key: str, value: Any) -> bool:
        """Установить значение настройки"""
        settings = self.load()
        settings[key] = value
        return self.save(settings)