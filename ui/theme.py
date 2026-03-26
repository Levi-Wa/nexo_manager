"""
Тёмная тема в стиле VS Code
"""

import tkinter as tk
from tkinter import ttk

class DarkTheme:
    """Тёмная тема"""
    
    BG_DARK = '#1e1e1e'
    BG_DARKER = '#252526'
    BG_LIGHTER = '#2d2d30'
    BG_ACCENT = '#007acc'
    
    FG_PRIMARY = '#cccccc'
    FG_SECONDARY = '#858585'
    FG_ACCENT = '#4ec9b0'
    
    BORDER = '#3e3e42'
    
    LOG_INFO = '#cccccc'
    LOG_SUCCESS = '#4ec9b0'
    LOG_WARN = '#dcdcaa'
    LOG_ERROR = '#f14c4c'
    
    @classmethod
    def apply(cls, root: tk.Tk):
        """Применить тему"""
        style = ttk.Style()
        
        try:
            style.theme_use('clam')
        except:
            pass
        
        style.configure('.', 
            background=cls.BG_DARK,
            foreground=cls.FG_PRIMARY,
            bordercolor=cls.BORDER,
            darkcolor=cls.BG_DARKER,
            lightcolor=cls.BG_LIGHTER,
            troughcolor=cls.BG_DARKER,
            focuscolor=cls.BG_ACCENT,
            selectbackground=cls.BG_ACCENT,
            selectforeground='white',
            fieldbackground=cls.BG_LIGHTER,
            font=('Segoe UI', 9)
        )
        
        style.configure('TFrame', background=cls.BG_DARK)
        style.configure('Dark.TFrame', background=cls.BG_DARKER)
        
        style.configure('TLabel', background=cls.BG_DARK, foreground=cls.FG_PRIMARY)
        style.configure('Header.TLabel', font=('Segoe UI', 11, 'bold'))
        style.configure('Secondary.TLabel', foreground=cls.FG_SECONDARY, font=('Segoe UI', 8))
        
        style.configure('TButton',
            background=cls.BG_LIGHTER,
            foreground=cls.FG_PRIMARY,
            borderwidth=1,
            focuscolor='none',
            padding=(10, 5)
        )
        style.map('TButton',
            background=[('active', cls.BG_ACCENT), ('pressed', '#005a9e')],
            foreground=[('active', 'white')]
        )
        
        style.configure('Accent.TButton',
            background=cls.BG_ACCENT,
            foreground='white',
            font=('Segoe UI', 9, 'bold')
        )
        style.map('Accent.TButton',
            background=[('active', '#005a9e')]
        )
        
        style.configure('TEntry',
            fieldbackground=cls.BG_LIGHTER,
            foreground=cls.FG_PRIMARY,
            bordercolor=cls.BORDER,
            insertcolor=cls.FG_PRIMARY
        )
        
        style.configure('TLabelframe',
            background=cls.BG_DARK,
            foreground=cls.FG_PRIMARY,
            bordercolor=cls.BORDER
        )
        style.configure('TLabelframe.Label',
            background=cls.BG_DARK,
            foreground=cls.FG_ACCENT,
            font=('Segoe UI', 9, 'bold')
        )
        
        style.configure('TNotebook',
            background=cls.BG_DARKER,
            borderwidth=0
        )
        style.configure('TNotebook.Tab',
            background=cls.BG_DARKER,
            foreground=cls.FG_SECONDARY,
            padding=[20, 8]
        )
        style.map('TNotebook.Tab',
            background=[('selected', cls.BG_DARK)],
            foreground=[('selected', cls.FG_PRIMARY)]
        )
        
        style.configure('Treeview',
            background=cls.BG_LIGHTER,
            foreground=cls.FG_PRIMARY,
            fieldbackground=cls.BG_LIGHTER
        )
        style.map('Treeview',
            background=[('selected', cls.BG_ACCENT)],
            foreground=[('selected', 'white')]
        )
        
        style.configure('TScrollbar',
            background=cls.BG_DARKER,
            troughcolor=cls.BG_DARK,
            arrowcolor=cls.FG_SECONDARY
        )
        
        style.configure('TCheckbutton', background=cls.BG_DARK, foreground=cls.FG_PRIMARY)
        style.configure('TRadiobutton', background=cls.BG_DARK, foreground=cls.FG_PRIMARY)
        style.configure('TSeparator', background=cls.BORDER)
        
        root.configure(bg=cls.BG_DARK)