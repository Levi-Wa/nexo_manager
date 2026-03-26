#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Nexo Manager v3.0 - Professional Nexo Plugin Manager
"""

import sys
import os

# Добавляем корневую папку в путь
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT_DIR)

def main():
    """Точка входа"""
    # DPI для Windows
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(2)
    except:
        pass
    
    # Проверяем зависимости
    try:
        import yaml
    except ImportError:
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyyaml"])
        
    try:
        from PIL import Image
    except ImportError:
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "Pillow"])
    
    # Запускаем приложение
    import tkinter as tk
    from ui.main_window import NexoMainWindow
    
    root = tk.Tk()
    app = NexoMainWindow(root)
    root.mainloop()

if __name__ == "__main__":
    main()