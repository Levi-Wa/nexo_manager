"""
Изометрический рендер блоков
"""

import math
from typing import Dict, List, Optional
from PIL import Image, ImageDraw
import os

class Vector3:
    """3D вектор"""
    def __init__(self, x=0, y=0, z=0):
        self.x = x
        self.y = y
        self.z = z
        
    def rotate_y(self, angle_deg):
        rad = math.radians(angle_deg)
        cos_a, sin_a = math.cos(rad), math.sin(rad)
        return Vector3(
            self.x * cos_a + self.z * sin_a,
            self.y,
            -self.x * sin_a + self.z * cos_a
        )
        
    def rotate_x(self, angle_deg):
        rad = math.radians(angle_deg)
        cos_a, sin_a = math.cos(rad), math.sin(rad)
        return Vector3(
            self.x,
            self.y * cos_a - self.z * sin_a,
            self.y * sin_a + self.z * cos_a
        )
        
    def to_isometric(self):
        iso_x = (self.x - self.z) * math.cos(math.radians(30))
        iso_y = -self.y + (self.x + self.z) * math.sin(math.radians(30))
        return (iso_x, iso_y)

class Face:
    """Грань для рендера"""
    def __init__(self, vertices: List[Vector3], texture: Image.Image, 
                 normal: Vector3, brightness: float = 1.0):
        self.vertices = vertices
        self.texture = texture
        self.normal = normal
        self.brightness = brightness
        self.depth = 0
        
    def calculate_depth(self):
        center_x = sum(v.x for v in self.vertices) / len(self.vertices)
        center_y = sum(v.y for v in self.vertices) / len(self.vertices)
        center_z = sum(v.z for v in self.vertices) / len(self.vertices)
        self.depth = center_x + center_y + center_z
        return self.depth

class IsometricBlockRenderer:
    """Изометрический рендер блоков"""
    
    FACE_NORMALS = {
        'up':    Vector3(0, 1, 0),
        'down':  Vector3(0, -1, 0),
        'north': Vector3(0, 0, -1),
        'south': Vector3(0, 0, 1),
        'east':  Vector3(1, 0, 0),
        'west':  Vector3(-1, 0, 0)
    }
    
    FACE_BRIGHTNESS = {
        'up': 1.0, 'down': 0.5,
        'north': 0.6, 'south': 0.6,
        'east': 0.8, 'west': 0.8
    }
    
    def __init__(self, size: int = 200):
        self.size = size
        self.scale = size / 24
        
    def render_block(self, textures: Dict[str, any], 
                     rotation_y: float = 45, rotation_x: float = 30) -> Optional[Image.Image]:
        """Рендер блока из текстур"""
        if not textures:
            return None
            
        tex_map = self._normalize_textures(textures)
        if not tex_map:
            return None
            
        faces = self._create_cube_faces(tex_map)
        
        for face in faces:
            face.vertices = [v.rotate_y(rotation_y).rotate_x(rotation_x) for v in face.vertices]
            face.normal = face.normal.rotate_y(rotation_y).rotate_x(rotation_x)
            
        for face in faces:
            face.calculate_depth()
        faces.sort(key=lambda f: f.depth)
        
        result = Image.new('RGBA', (self.size, self.size), (0, 0, 0, 0))
        center_x = self.size // 2
        center_y = self.size // 2
        
        for face in faces:
            if face.normal.z < -0.1:
                continue
            self._draw_face(result, face, center_x, center_y)
            
        return result
        
    def _normalize_textures(self, textures: Dict) -> Dict[str, Image.Image]:
        """Нормализация текстур"""
        result = {}
        
        all_tex = None
        if 'all' in textures:
            all_tex = self._load_texture(textures['all'])
            
        face_mapping = {
            'up': ['up', 'top', 'end'],
            'down': ['down', 'bottom'],
            'north': ['north', 'front'],
            'south': ['south', 'back'],
            'east': ['east', 'right', 'side'],
            'west': ['west', 'left', 'side']
        }
        
        for face_name, aliases in face_mapping.items():
            tex = None
            for alias in aliases:
                if alias in textures and textures[alias]:
                    tex = self._load_texture(textures[alias])
                    if tex:
                        break
            if not tex and all_tex:
                tex = all_tex
            if tex:
                result[face_name] = tex
                
        return result
        
    def _load_texture(self, source) -> Optional[Image.Image]:
        """Загрузка текстуры"""
        try:
            if isinstance(source, Image.Image):
                return source.convert('RGBA')
            elif isinstance(source, str) and os.path.exists(source):
                return Image.open(source).convert('RGBA')
        except:
            pass
        return None
        
    def _create_cube_faces(self, textures: Dict[str, Image.Image]) -> List[Face]:
        """Создание граней куба"""
        faces = []
        s = 8  # half-size
        
        vertices = {
            'nwd': Vector3(-s, -s, -s),
            'ned': Vector3(s, -s, -s),
            'sed': Vector3(s, -s, s),
            'swd': Vector3(-s, -s, s),
            'nwu': Vector3(-s, s, -s),
            'neu': Vector3(s, s, -s),
            'seu': Vector3(s, s, s),
            'swu': Vector3(-s, s, s),
        }
        
        face_defs = {
            'up':    ['nwu', 'neu', 'seu', 'swu'],
            'down':  ['swd', 'sed', 'ned', 'nwd'],
            'north': ['neu', 'nwu', 'nwd', 'ned'],
            'south': ['swu', 'seu', 'sed', 'swd'],
            'east':  ['seu', 'neu', 'ned', 'sed'],
            'west':  ['nwu', 'swu', 'swd', 'nwd'],
        }
        
        for face_name, vert_names in face_defs.items():
            if face_name not in textures:
                continue
            face_verts = [vertices[vn] for vn in vert_names]
            faces.append(Face(
                vertices=face_verts,
                texture=textures[face_name],
                normal=self.FACE_NORMALS[face_name],
                brightness=self.FACE_BRIGHTNESS[face_name]
            ))
            
        return faces
        
    def _draw_face(self, result: Image.Image, face: Face, cx: int, cy: int):
        """Рисование грани"""
        if not face.texture:
            return
            
        points_2d = []
        for v in face.vertices:
            iso = v.to_isometric()
            px = int(cx + iso[0] * self.scale)
            py = int(cy + iso[1] * self.scale)
            points_2d.append((px, py))
            
        min_x = min(p[0] for p in points_2d)
        max_x = max(p[0] for p in points_2d)
        min_y = min(p[1] for p in points_2d)
        max_y = max(p[1] for p in points_2d)
        
        width = max(1, max_x - min_x)
        height = max(1, max_y - min_y)
        
        tex = face.texture.copy()
        if face.brightness < 1.0:
            tex = self._apply_brightness(tex, face.brightness)
            
        tex_scaled = tex.resize((width, height), Image.NEAREST)
        
        mask = Image.new('L', (result.width, result.height), 0)
        mask_draw = ImageDraw.Draw(mask)
        mask_draw.polygon(points_2d, fill=255)
        
        temp = Image.new('RGBA', (result.width, result.height), (0, 0, 0, 0))
        
        try:
            temp.paste(tex_scaled, (min_x, min_y))
            temp.putalpha(mask)
            result.paste(temp, (0, 0), temp)
        except:
            pass
            
    def _apply_brightness(self, img: Image.Image, brightness: float) -> Image.Image:
        """Применение яркости"""
        result = img.copy()
        pixels = result.load()
        
        for y in range(result.height):
            for x in range(result.width):
                p = pixels[x, y]
                if len(p) == 4 and p[3] > 0:
                    pixels[x, y] = (
                        int(p[0] * brightness),
                        int(p[1] * brightness),
                        int(p[2] * brightness),
                        p[3]
                    )
        return result
        
    def render_item(self, texture_path: str, size: int = 100, rotation: float = -22) -> Optional[Image.Image]:
        """Рендер предмета (плоский с наклоном)"""
        tex = self._load_texture(texture_path)
        if not tex:
            return None
            
        tex = tex.resize((size, size), Image.NEAREST)
        
        canvas_size = int(size * 1.5)
        result = Image.new('RGBA', (canvas_size, canvas_size), (0, 0, 0, 0))
        
        offset = (canvas_size - size) // 2
        result.paste(tex, (offset, offset), tex)
        result = result.rotate(rotation, expand=False, resample=Image.NEAREST, fillcolor=(0, 0, 0, 0))
        
        return result