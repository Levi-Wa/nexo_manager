"""
Система резервного копирования
"""

import os
import zipfile
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional

class BackupManager:
    """Менеджер резервных копий"""
    
    def __init__(self, app_dir: str):
        self.backup_dir = Path(app_dir) / "backups"
        self.backup_dir.mkdir(exist_ok=True)
        
    def create(self, paths: List[str], name: str = "backup") -> Optional[str]:
        """Создать бэкап"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        zip_name = f"{name}_{timestamp}.zip"
        zip_path = self.backup_dir / zip_name
        
        try:
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
                for source in paths:
                    source_path = Path(source)
                    if not source_path.exists():
                        continue
                    if source_path.is_file():
                        zf.write(source_path, source_path.name)
                    else:
                        base_name = source_path.name
                        for file_path in source_path.rglob('*'):
                            if file_path.is_file():
                                arcname = str(Path(base_name) / file_path.relative_to(source_path))
                                zf.write(file_path, arcname)
            return str(zip_path)
        except Exception as e:
            print(f"Backup error: {e}")
            return None
            
    def list_backups(self) -> List[Dict]:
        """Список всех бэкапов"""
        backups = []
        for file in self.backup_dir.glob('*.zip'):
            stat = file.stat()
            backups.append({
                'name': file.name,
                'path': str(file),
                'size': stat.st_size,
                'size_mb': round(stat.st_size / (1024 * 1024), 2),
                'date': datetime.fromtimestamp(stat.st_mtime),
                'date_str': datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M")
            })
        return sorted(backups, key=lambda x: x['date'], reverse=True)
        
    def restore(self, zip_path: str, target_dir: str) -> bool:
        """Восстановить из бэкапа"""
        try:
            with zipfile.ZipFile(zip_path, 'r') as zf:
                zf.extractall(target_dir)
            return True
        except:
            return False
            
    def delete(self, zip_path: str) -> bool:
        """Удалить бэкап"""
        try:
            os.remove(zip_path)
            return True
        except:
            return False