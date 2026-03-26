"""
Рендер JSON моделей Minecraft/Blockbench
"""

import json
import os
from typing import Dict, Optional, Tuple
from PIL import Image

from .isometric import IsometricBlockRenderer

class JSONModelRenderer:
    """Рендер JSON моделей"""
    
    BUILTIN_PARENTS = {
        'block/block': {'elements': [{'from': [0,0,0], 'to': [16,16,16]}]},
        'block/cube': {'elements': [{'from': [0,0,0], 'to': [16,16,16]}]},
        'block/cube_all': {'elements': [{'from': [0,0,0], 'to': [16,16,16]}]},
        'item/generated': {},
        'item/handheld': {},
    }
    
    def __init__(self, pack_path: str):
        self.pack_path = pack_path
        self.model_cache = {}
        self.texture_cache = {}
        self.renderer = IsometricBlockRenderer(220)
        
    def render(self, model_path: str, size: int = 220) -> Tuple[Optional[Image.Image], dict]:
        """Рендер модели"""
        self.renderer = IsometricBlockRenderer(size)
        
        try:
            model_data = self._load_model_with_parents(model_path)
            
            if not model_data:
                return None, {'error': 'Failed to load model'}
                
            info = {
                'elements': len(model_data.get('elements', [])),
                'textures': list(model_data.get('textures', {}).keys()),
                'parent': model_data.get('_parent_chain', [])
            }
            
            textures = self._resolve_textures(model_data, model_path)
            
            if not textures:
                return None, {**info, 'error': 'No textures found'}
                
            img = self.renderer.render_block(textures)
            return img, info
            
        except Exception as e:
            return None, {'error': str(e)}
            
    def _load_model_with_parents(self, model_path: str) -> Optional[dict]:
        """Загрузка модели с parent"""
        if model_path in self.model_cache:
            return self.model_cache[model_path]
            
        try:
            with open(model_path, 'r', encoding='utf-8') as f:
                model = json.load(f)
        except:
            return None
            
        parent_chain = []
        
        if 'parent' in model:
            parent_name = model['parent']
            parent_chain.append(parent_name)
            parent_data = self._load_parent(parent_name, model_path)
            
            if parent_data:
                merged = self._merge_models(parent_data, model)
                merged['_parent_chain'] = parent_chain
                self.model_cache[model_path] = merged
                return merged
                
        self.model_cache[model_path] = model
        return model
        
    def _load_parent(self, parent_name: str, child_path: str) -> Optional[dict]:
        """Загрузка parent модели"""
        for builtin_name, builtin_data in self.BUILTIN_PARENTS.items():
            if parent_name.endswith(builtin_name) or parent_name == builtin_name:
                return builtin_data.copy()
                
        if ':' in parent_name:
            ns, path = parent_name.split(':', 1)
        else:
            ns = 'minecraft'
            path = parent_name
            
        for prefix in ['block/', 'item/', 'models/']:
            if path.startswith(prefix):
                path = path[len(prefix):]
                
        search_paths = []
        for namespace in [ns, 'nexo', 'minecraft', 'custom']:
            search_paths.append(os.path.join(self.pack_path, 'assets', namespace, 'models', path + '.json'))
            search_paths.append(os.path.join(self.pack_path, 'assets', namespace, 'models', 'block', path + '.json'))
            search_paths.append(os.path.join(self.pack_path, 'assets', namespace, 'models', 'item', path + '.json'))
            
        child_dir = os.path.dirname(child_path)
        search_paths.append(os.path.join(child_dir, path + '.json'))
        
        for p in search_paths:
            if os.path.exists(p):
                return self._load_model_with_parents(p)
                
        return None
        
    def _merge_models(self, parent: dict, child: dict) -> dict:
        """Мерж моделей"""
        result = parent.copy()
        
        if 'textures' in parent or 'textures' in child:
            result['textures'] = {**parent.get('textures', {}), **child.get('textures', {})}
            
        if 'elements' in child:
            result['elements'] = child['elements']
        elif 'elements' not in result:
            result['elements'] = [{'from': [0,0,0], 'to': [16,16,16]}]
            
        for key in ['display', 'texture_size', 'gui_light']:
            if key in child:
                result[key] = child[key]
                
        return result
        
    def _resolve_textures(self, model: dict, model_path: str) -> Dict[str, Image.Image]:
        """Разрешение текстур"""
        result = {}
        tex_dict = model.get('textures', {})
        
        for key, value in tex_dict.items():
            if isinstance(value, str) and not value.startswith('#'):
                img = self._load_texture(value, model_path)
                if img:
                    result[key] = img
                    
        for key, value in tex_dict.items():
            if isinstance(value, str) and value.startswith('#'):
                ref = value[1:]
                if ref in result:
                    result[key] = result[ref]
                    
        face_mapping = {
            'up': ['up', 'top', 'end', 'all', 'particle', '0', '1', '2'],
            'down': ['down', 'bottom', 'end', 'all'],
            'north': ['north', 'front', 'side', 'all'],
            'south': ['south', 'back', 'side', 'all'],
            'east': ['east', 'side', 'all'],
            'west': ['west', 'side', 'all'],
        }
        
        final = {}
        for face, aliases in face_mapping.items():
            for alias in aliases:
                if alias in result:
                    final[face] = result[alias]
                    break
                    
        return final
        
    def _load_texture(self, tex_path: str, model_path: str) -> Optional[Image.Image]:
        """Загрузка текстуры"""
        if tex_path in self.texture_cache:
            return self.texture_cache[tex_path]
            
        tex_path = tex_path.strip()
        
        for ext in ['.png', '.PNG']:
            if tex_path.endswith(ext):
                tex_path = tex_path[:-len(ext)]
                break
                
        if ':' in tex_path:
            ns, path = tex_path.split(':', 1)
        else:
            ns = 'minecraft'
            path = tex_path
            
        search = []
        for namespace in [ns, 'nexo', 'minecraft', 'custom']:
            search.append(os.path.join(self.pack_path, 'assets', namespace, 'textures', path + '.png'))
            
        model_dir = os.path.dirname(model_path)
        if 'models' in model_dir:
            search.append(os.path.join(model_dir.replace('models', 'textures'), path + '.png'))
            
        for p in search:
            if os.path.exists(p):
                try:
                    img = Image.open(p).convert('RGBA')
                    self.texture_cache[tex_path] = img
                    return img
                except:
                    pass
                    
        return None