"""
Валидатор конфигурации Nexo
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum

class Severity(Enum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"

@dataclass
class ValidationIssue:
    """Проблема валидации"""
    severity: Severity
    message: str
    path: str
    suggestion: Optional[str] = None
    doc_link: Optional[str] = None
    item_id: str = ""

class NexoValidator:
    """Валидатор конфигураций Nexo"""
    
    DOCS_BASE = "https://docs.nexomc.com"
    
    REQUIRED_FIELDS = {
        'item': ['itemname', 'material'],
        'block': ['itemname', 'material'],
        'furniture': ['itemname', 'material'],
    }
    
    def __init__(self):
        self.issues: List[ValidationIssue] = []
        
    def validate_item(self, item_id: str, data: Dict[str, Any], item_type: str = 'item') -> List[ValidationIssue]:
        """Полная валидация предмета"""
        self.issues = []
        
        self._check_required_fields(data, item_type)
        self._check_pack_section(data)
        
        if 'Mechanics' in data:
            self._check_mechanics(data['Mechanics'], item_type)
            
        return self.issues
        
    def _check_required_fields(self, data: Dict, item_type: str):
        """Проверка обязательных полей"""
        required = self.REQUIRED_FIELDS.get(item_type, self.REQUIRED_FIELDS['item'])
        
        for field in required:
            if field not in data:
                self.issues.append(ValidationIssue(
                    severity=Severity.ERROR,
                    message=f"Missing required field: {field}",
                    path=field,
                    suggestion=f"Add '{field}' to your configuration",
                    doc_link=f"{self.DOCS_BASE}/configuration/items-advanced"
                ))
                
    def _check_pack_section(self, data: Dict):
        """Проверка секции Pack"""
        pack = data.get('Pack', {})
        if not isinstance(pack, dict):
            return
            
        model = pack.get('model')
        if model and ':' not in model and '/' not in model:
            self.issues.append(ValidationIssue(
                severity=Severity.WARNING,
                message=f"Model path may be incomplete: {model}",
                path="Pack.model",
                suggestion="Use format: namespace:path or path/to/model"
            ))
            
    def _check_mechanics(self, mechanics: Dict, item_type: str):
        """Проверка механик"""
        if not isinstance(mechanics, dict):
            self.issues.append(ValidationIssue(
                severity=Severity.ERROR,
                message="Mechanics must be a dictionary",
                path="Mechanics"
            ))
            return
            
        noteblock = mechanics.get('noteblock')
        if noteblock and isinstance(noteblock, dict):
            custom_var = noteblock.get('custom_variation')
            if custom_var is not None and not isinstance(custom_var, int):
                self.issues.append(ValidationIssue(
                    severity=Severity.ERROR,
                    message=f"custom_variation must be an integer",
                    path="Mechanics.noteblock.custom_variation",
                    doc_link=f"{self.DOCS_BASE}/mechanics/custom-block-mechanics/noteblock-mechanic"
                ))
                
    def get_errors(self) -> List[ValidationIssue]:
        return [i for i in self.issues if i.severity == Severity.ERROR]
        
    def get_warnings(self) -> List[ValidationIssue]:
        return [i for i in self.issues if i.severity == Severity.WARNING]
        
    def has_errors(self) -> bool:
        return any(i.severity == Severity.ERROR for i in self.issues)