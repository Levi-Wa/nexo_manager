"""
Главное окно приложения
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
import webbrowser
from datetime import datetime

from ui.theme import DarkTheme
from core.settings import SettingsManager
from core.backup import BackupManager

class NexoMainWindow:
    """Главное окно приложения"""
    
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("⚡ Nexo Manager v3.0")
        
        # Применяем тему
        DarkTheme.apply(self.root)
        
        # Инициализация
        self.app_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.settings_mgr = SettingsManager(self.app_dir)
        self.backup_mgr = BackupManager(self.app_dir)
        self.settings = self.settings_mgr.load()
        
        # Геометрия
        self.root.geometry(self.settings.get('geometry', '1800x1000'))
        self.root.minsize(1400, 800)
        
        # Создаём UI
        self.create_ui()
        self.bind_events()
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.log("⚡ Nexo Manager v3.0 started", "SUCCESS")
        
    def create_ui(self):
        """Создание интерфейса"""
        main = ttk.Frame(self.root)
        main.pack(fill=tk.BOTH, expand=True)
        
        # Toolbar
        self.create_toolbar(main)
        
        # Content
        content = ttk.Frame(main)
        content.pack(fill=tk.BOTH, expand=True)
        
        # Activity bar
        self.activity_bar = self.create_activity_bar(content)
        self.activity_bar.pack(side=tk.LEFT, fill=tk.Y)
        
        # Notebook
        self.main_area = ttk.Notebook(content)
        self.main_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Импортируем панели здесь чтобы избежать circular import
        from ui.items_panel import ItemsPanel
        from ui.creator_panel import CreatorPanel
        from ui.validator_panel import ValidatorPanel
        
        self.items_panel = ItemsPanel(self.main_area, self)
        self.creator_panel = CreatorPanel(self.main_area, self)
        self.validator_panel = ValidatorPanel(self.main_area, self)
        
        self.main_area.add(self.items_panel, text="📦  Items")
        self.main_area.add(self.creator_panel, text="✨  Creator")
        self.main_area.add(self.validator_panel, text="🔍  Validator")
        
        # Bottom panel
        self.create_bottom_panel(main)
        
    def create_toolbar(self, parent):
        """Toolbar"""
        toolbar = ttk.Frame(parent, style='Dark.TFrame')
        toolbar.pack(fill=tk.X, padx=5, pady=5)
        
        left = ttk.Frame(toolbar, style='Dark.TFrame')
        left.pack(side=tk.LEFT)
        
        ttk.Button(left, text="📁 Open Project", command=self.open_project, width=15).pack(side=tk.LEFT, padx=2)
        ttk.Button(left, text="💾 Save", command=self.save_all, width=8).pack(side=tk.LEFT, padx=2)
        ttk.Button(left, text="🔄 Reload", command=self.reload_all, width=8).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(left, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=3)
        
        ttk.Button(left, text="🔍 Scan", command=self.scan_all, style='Accent.TButton', width=10).pack(side=tk.LEFT, padx=2)
        ttk.Button(left, text="✨ New Item", command=self.new_item, width=12).pack(side=tk.LEFT, padx=2)
        
        right = ttk.Frame(toolbar, style='Dark.TFrame')
        right.pack(side=tk.RIGHT)
        
        ttk.Button(right, text="⚙️", command=self.open_settings, width=3).pack(side=tk.RIGHT, padx=2)
        ttk.Button(right, text="❓", command=self.open_help, width=3).pack(side=tk.RIGHT, padx=2)
        
    def create_activity_bar(self, parent):
        """Activity bar (как в VS Code)"""
        activity = ttk.Frame(parent, style='Dark.TFrame', width=50)
        
        buttons = [
            ("📦", lambda: self.main_area.select(0)),
            ("✨", lambda: self.main_area.select(1)),
            ("🔍", lambda: self.main_area.select(2)),
            ("💾", self.open_backup),
            ("📚", self.open_docs),
        ]
        
        for icon, cmd in buttons:
            btn = tk.Button(
                activity, text=icon, font=('Segoe UI', 16),
                bg=DarkTheme.BG_DARKER, fg=DarkTheme.FG_SECONDARY,
                activebackground=DarkTheme.BG_ACCENT, activeforeground='white',
                bd=0, cursor='hand2', command=cmd, width=3, height=2
            )
            btn.pack(pady=5)
            
        return activity
        
    def create_bottom_panel(self, parent):
        """Нижняя панель"""
        bottom = ttk.Frame(parent, style='Dark.TFrame')
        bottom.pack(fill=tk.X, side=tk.BOTTOM)
        
        # Status
        status = ttk.Frame(bottom, style='Dark.TFrame')
        status.pack(fill=tk.X)
        
        self.status_var = tk.StringVar(value="✅ Ready")
        ttk.Label(status, textvariable=self.status_var, style='Secondary.TLabel').pack(side=tk.LEFT, padx=10, pady=3)
        
        self.items_count_var = tk.StringVar(value="📦 0")
        self.glyphs_count_var = tk.StringVar(value="🔤 0")
        
        ttk.Label(status, textvariable=self.items_count_var, style='Secondary.TLabel').pack(side=tk.RIGHT, padx=5)
        ttk.Label(status, textvariable=self.glyphs_count_var, style='Secondary.TLabel').pack(side=tk.RIGHT, padx=5)
        
        # Log toggle
        self.log_toggle_btn = tk.Button(
            status, text="▲ Output", bg=DarkTheme.BG_DARKER, fg=DarkTheme.FG_SECONDARY,
            bd=0, cursor='hand2', command=self.toggle_log, font=('Segoe UI', 8)
        )
        self.log_toggle_btn.pack(side=tk.RIGHT, padx=5)
        
        # Log frame
        self.log_frame = ttk.LabelFrame(bottom, text=" 📋 Output ", padding=5)
        
        self.log_text = scrolledtext.ScrolledText(
            self.log_frame, height=6, wrap=tk.WORD, font=('Consolas', 9),
            bg=DarkTheme.BG_DARKER, fg=DarkTheme.FG_PRIMARY,
            insertbackground='white', selectbackground=DarkTheme.BG_ACCENT,
            padx=5, pady=5, bd=0
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        self.log_text.tag_configure('INFO', foreground=DarkTheme.LOG_INFO)
        self.log_text.tag_configure('SUCCESS', foreground=DarkTheme.LOG_SUCCESS)
        self.log_text.tag_configure('WARN', foreground=DarkTheme.LOG_WARN)
        self.log_text.tag_configure('ERROR', foreground=DarkTheme.LOG_ERROR)
        
        # Log buttons
        log_btns = ttk.Frame(self.log_frame)
        log_btns.pack(fill=tk.X, pady=(5, 0))
        
        ttk.Button(log_btns, text="📋 Копировать лог", command=self.copy_log, width=15).pack(side=tk.LEFT, padx=2)
        ttk.Button(log_btns, text="🗑 Очистить лог", command=self.clear_log, width=15).pack(side=tk.LEFT, padx=2)
        
        self.log_visible = False
        
    def copy_log(self):
        """Copy log to clipboard"""
        log_content = self.log_text.get(1.0, tk.END).strip()
        if log_content:
            self.root.clipboard_clear()
            self.root.clipboard_append(log_content)
            self.log("📋 Log copied to clipboard", "SUCCESS")
            
    def clear_log(self):
        """Clear log"""
        self.log_text.delete(1.0, tk.END)
        self.log("🗑 Log cleared", "INFO")
        
    def bind_events(self):
        """Привязка событий"""
        self.root.bind('<F5>', lambda e: self.scan_all())
        self.root.bind('<Control-s>', lambda e: self.save_all())
        self.root.bind('<Control-n>', lambda e: self.new_item())
        self.root.bind('<F1>', lambda e: self.open_help())
        
    # === Команды ===
    
    def open_project(self):
        """Открыть проект"""
        folder = filedialog.askdirectory(title="Select Nexo plugin folder")
        if folder:
            items_path = os.path.join(folder, 'items')
            pack_path = os.path.join(folder, 'pack')
            glyphs_path = os.path.join(folder, 'glyphs')
            
            if os.path.exists(items_path):
                self.settings['items_folder'] = items_path
            if os.path.exists(pack_path):
                self.settings['pack_folder'] = pack_path
            if os.path.exists(glyphs_path):
                self.settings['glyphs_folder'] = glyphs_path
                
            self.log(f"📁 Opened: {folder}", "SUCCESS")
            self.scan_all()
            
    def save_all(self):
        """Сохранить"""
        self.save_settings()
        self.log("💾 Saved", "SUCCESS")
        
    def reload_all(self):
        """Перезагрузить"""
        self.scan_all()
        
    def scan_all(self):
        """Сканировать"""
        if hasattr(self, 'items_panel'):
            self.items_panel.scan()
        self.log("🔍 Scan completed", "SUCCESS")
        
    def new_item(self):
        """Новый предмет"""
        self.main_area.select(1)
        
    def open_backup(self):
        """Бэкап"""
        messagebox.showinfo("Backup", "Backup manager coming soon!")
        
    def open_docs(self):
        """Документация"""
        webbrowser.open("https://docs.nexomc.com/")
        
    def open_settings(self):
        """Настройки"""
        messagebox.showinfo("Settings", "Settings dialog coming soon!")
        
    def open_help(self):
        """Справка"""
        messagebox.showinfo(
            "Help",
            "Nexo Manager v3.0\n\n"
            "Shortcuts:\n"
            "F5 - Scan\n"
            "Ctrl+S - Save\n"
            "Ctrl+N - New Item\n"
            "F1 - Help\n\n"
            "Docs: https://docs.nexomc.com/"
        )
        
    def toggle_log(self):
        """Показать/скрыть лог"""
        if self.log_visible:
            self.log_frame.pack_forget()
            self.log_toggle_btn.config(text="▲ Output")
            self.log_visible = False
        else:
            self.log_frame.pack(fill=tk.BOTH, expand=False)
            self.log_toggle_btn.config(text="▼ Output")
            self.log_visible = True
            
    def log(self, message: str, level: str = "INFO"):
        """Логирование"""
        timestamp = datetime.now().strftime("[%H:%M:%S]")
        icons = {"INFO": "ℹ️", "SUCCESS": "✅", "WARN": "⚠️", "ERROR": "❌"}
        
        if hasattr(self, 'log_text'):
            self.log_text.insert(tk.END, f"{timestamp} {icons.get(level, '')} {message}\n", level)
            self.log_text.see(tk.END)
            
        self.status_var.set(f"{icons.get(level, '')} {message}")
        
    def save_settings(self):
        """Сохранить настройки"""
        self.settings['geometry'] = self.root.geometry()
        self.settings_mgr.save(self.settings)
        
    def on_close(self):
        """Закрытие"""
        self.save_settings()
        self.root.destroy()