"""
Сканер YAML файлов Nexo
"""

import os
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime

import yaml

@dataclass
class NexoItem:
    """Представление предмета Nexo"""
    id: str
    file_path: str
    filename: str
    relative_path: str
    data: Dict[str, Any]
    item_type: str = "unknown"
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    
    @property
    def has_model(self) -> bool:
        return bool(self._get_nested('Pack.model') or self._get_nested('model'))
        
    @property
    def has_texture(self) -> bool:
        return bool(
            self._get_nested('Pack.texture') or 
            self._get_nested('texture') or 
            self._get_nested('textures')
        )
        
    @property
    def display_name(self) -> Optional[str]:
        return self._get_nested('itemname') or self._get_nested('displayname')
        
    def _get_nested(self, path: str) -> Any:
        keys = path.split('.')
        value = self.data
        for key in keys:
            if isinstance(value, dict):
                value = value.get(key)
            else:
                return None
        return value

@dataclass 
class NexoGlyph:
    """Представление глифа Nexo"""
    id: str
    file_path: str
    filename: str
    data: Dict[str, Any]
    
    @property
    def char(self) -> str:
        return self.data.get('char', '?')
        
    @property
    def texture(self) -> Optional[str]:
        return self.data.get('texture')

class NexoScanner:
    """Сканер файлов Nexo"""
    
    EXCLUDED_KEYS = frozenset({
        'info', 'settings', 'config', 
        'INFO', 'Settings', 'Config',
    })
    
    def __init__(self):
        self.items: Dict[str, NexoItem] = {}
        self.glyphs: Dict[str, NexoGlyph] = {}
        self.scan_errors: List[str] = []
        self.last_scan: Optional[datetime] = None
        
    def scan_items(self, items_folder: str) -> Tuple[int, int]:
        """Сканировать папку items"""
        self.items.clear()
        self.scan_errors.clear()
        
        if not items_folder or not os.path.exists(items_folder):
            return 0, 0
            
        items_path = Path(items_folder)
        found = 0
        errors = 0
        
        for yaml_file in items_path.rglob('*.y*ml'):
            if yaml_file.suffix.lower() not in ['.yml', '.yaml']:
                continue
                
            try:
                with open(yaml_file, 'r', encoding='utf-8') as f:
                    data = yaml.safe_load(f)
                    
                if not data or not isinstance(data, dict):
                    continue
                    
                for key, value in data.items():
                    if key in self.EXCLUDED_KEYS:
                        continue
                    if not isinstance(value, dict):
                        continue
                        
                    item = NexoItem(
                        id=key,
                        file_path=str(yaml_file),
                        filename=yaml_file.name,
                        relative_path=str(yaml_file.relative_to(items_path)),
                        data=value,
                        item_type=self._detect_type(value)
                    )
                    self.items[key] = item
                    found += 1
                    
            except yaml.YAMLError as e:
                self.scan_errors.append(f"YAML error in {yaml_file.name}: {e}")
                errors += 1
            except Exception as e:
                self.scan_errors.append(f"Error reading {yaml_file.name}: {e}")
                errors += 1
                
        self.last_scan = datetime.now()
        return found, errors
        
    def scan_glyphs(self, glyphs_folder: str) -> Tuple[int, int]:
        """Сканировать папку glyphs"""
        self.glyphs.clear()
        
        if not glyphs_folder or not os.path.exists(glyphs_folder):
            return 0, 0
            
        glyphs_path = Path(glyphs_folder)
        found = 0
        errors = 0
        
        for yaml_file in glyphs_path.rglob('*.y*ml'):
            if yaml_file.suffix.lower() not in ['.yml', '.yaml']:
                continue
                
            try:
                with open(yaml_file, 'r', encoding='utf-8') as f:
                    data = yaml.safe_load(f)
                    
                if not data or not isinstance(data, dict):
                    continue
                    
                for key, value in data.items():
                    if not isinstance(value, dict):
                        continue
                        
                    glyph = NexoGlyph(
                        id=key,
                        file_path=str(yaml_file),
                        filename=yaml_file.name,
                        data=value
                    )
                    self.glyphs[key] = glyph
                    found += 1
                    
            except Exception as e:
                self.scan_errors.append(f"Error reading {yaml_file.name}: {e}")
                errors += 1
                
        return found, errors
        
    def _detect_type(self, data: Dict) -> str:
        """Определить тип предмета"""
        mechanics = data.get('Mechanics', {})
        if mechanics:
            mechanics_str = str(mechanics).lower()
            if 'furniture' in mechanics_str:
                return 'furniture'
            if 'noteblock' in mechanics_str or 'stringblock' in mechanics_str:
                return 'block'
        if isinstance(data.get('textures'), dict):
            return 'block'
        return 'item'
        
    def get_items_sorted(self) -> List[NexoItem]:
        """Получить отсортированный список предметов"""
        return sorted(self.items.values(), key=lambda x: x.id.lower())
        
    def get_glyphs_sorted(self) -> List[NexoGlyph]:
        """Получить отсортированный список глифов"""
        return sorted(self.glyphs.values(), key=lambda x: x.id.lower())