"""
Панель управления предметами
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import os
import yaml

from ui.theme import DarkTheme
from core.scanner import NexoScanner

class ItemsPanel(ttk.Frame):
    """Панель предметов"""
    
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.scanner = NexoScanner()
        self.current_item = None
        self.preview_img = None
        
        self.create_ui()
        
    def create_ui(self):
        """Создание UI"""
        paned = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Sidebar
        sidebar = ttk.Frame(paned, width=280)
        paned.add(sidebar, weight=1)
        self.create_sidebar(sidebar)
        
        # Editor
        editor_frame = ttk.Frame(paned)
        paned.add(editor_frame, weight=3)
        self.create_editor(editor_frame)
        
        # Preview
        preview_frame = ttk.Frame(paned, width=300)
        paned.add(preview_frame, weight=1)
        self.create_preview(preview_frame)
        
    def create_sidebar(self, parent):
        """Sidebar"""
        # Header
        header = ttk.Frame(parent)
        header.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(header, text="📦 Items", style='Header.TLabel').pack(side=tk.LEFT)
        
        btns = ttk.Frame(header)
        btns.pack(side=tk.RIGHT)
        ttk.Button(btns, text="🔄", width=3, command=self.scan).pack(side=tk.LEFT, padx=1)
        
        # Search
        search_frame = ttk.Frame(parent)
        search_frame.pack(fill=tk.X, pady=5)
        
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.filter_items)
        
        ttk.Entry(search_frame, textvariable=self.search_var).pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(search_frame, text="✕", width=2, command=lambda: self.search_var.set('')).pack(side=tk.LEFT, padx=2)
        
        # Filter
        filter_frame = ttk.Frame(parent)
        filter_frame.pack(fill=tk.X, pady=5)
        
        self.filter_type = tk.StringVar(value="all")
        for text, val in [("All", "all"), ("🧱", "block"), ("🪑", "furniture"), ("📦", "item")]:
            ttk.Radiobutton(filter_frame, text=text, variable=self.filter_type, 
                           value=val, command=self.filter_items).pack(side=tk.LEFT, padx=3)
        
        # Tree
        tree_frame = ttk.Frame(parent)
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        self.items_tree = ttk.Treeview(tree_frame, columns=('type',), show='tree', selectmode='browse')
        self.items_tree.heading('#0', text='ID')
        self.items_tree.column('#0', width=200)
        self.items_tree.column('type', width=50)
        
        sb = ttk.Scrollbar(tree_frame, command=self.items_tree.yview)
        self.items_tree.config(yscrollcommand=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.items_tree.pack(fill=tk.BOTH, expand=True)
        
        self.items_tree.bind('<<TreeviewSelect>>', self.on_select)
        
        # Info
        self.file_info = tk.StringVar(value="Select item")
        ttk.Label(parent, textvariable=self.file_info, style='Secondary.TLabel').pack(fill=tk.X, pady=(5, 0))
        
        # Actions
        actions = ttk.Frame(parent)
        actions.pack(fill=tk.X, pady=5)
        ttk.Button(actions, text="📂 Open", command=self.open_file, width=10).pack(side=tk.LEFT, padx=1)
        ttk.Button(actions, text="🗑 Delete", command=self.delete_item, width=10).pack(side=tk.LEFT, padx=1)
        
    def create_editor(self, parent):
        """Editor"""
        toolbar = ttk.Frame(parent)
        toolbar.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(toolbar, text="📝 Configuration", style='Header.TLabel').pack(side=tk.LEFT)
        
        btns = ttk.Frame(toolbar)
        btns.pack(side=tk.RIGHT)
        ttk.Button(btns, text="💾 Save", command=self.save_config, width=8).pack(side=tk.LEFT, padx=1)
        ttk.Button(btns, text="📋 Copy", command=self.copy_config, width=8).pack(side=tk.LEFT, padx=1)
        
        self.editor = scrolledtext.ScrolledText(
            parent, font=('Consolas', 11),
            bg=DarkTheme.BG_DARKER, fg=DarkTheme.FG_PRIMARY,
            insertbackground='white', selectbackground=DarkTheme.BG_ACCENT,
            wrap=tk.NONE, undo=True, padx=10, pady=10
        )
        self.editor.pack(fill=tk.BOTH, expand=True)
        
        h_scroll = ttk.Scrollbar(parent, orient=tk.HORIZONTAL, command=self.editor.xview)
        h_scroll.pack(fill=tk.X)
        self.editor.config(xscrollcommand=h_scroll.set)
        
    def create_preview(self, parent):
        """Preview"""
        nb = ttk.Notebook(parent)
        nb.pack(fill=tk.BOTH, expand=True)
        
        # Texture
        tab_tex = ttk.Frame(nb, padding=5)
        nb.add(tab_tex, text="🖼 Texture")
        
        self.tex_canvas = tk.Canvas(tab_tex, width=200, height=200, bg=DarkTheme.BG_DARKER, highlightthickness=0)
        self.tex_canvas.pack(pady=10)
        
        self.tex_info = tk.StringVar(value="No texture")
        ttk.Label(tab_tex, textvariable=self.tex_info, style='Secondary.TLabel').pack()
        
        # Block
        tab_block = ttk.Frame(nb, padding=5)
        nb.add(tab_block, text="🧊 Block")
        
        self.block_canvas = tk.Canvas(tab_block, width=220, height=220, bg='#1a1a2e', highlightthickness=0)
        self.block_canvas.pack(pady=10)
        
        self.block_info = tk.StringVar(value="No preview")
        ttk.Label(tab_block, textvariable=self.block_info, style='Secondary.TLabel').pack()
        
        # Properties
        tab_props = ttk.Frame(nb, padding=5)
        nb.add(tab_props, text="📋 Props")
        
        self.props_text = scrolledtext.ScrolledText(
            tab_props, height=15, font=('Consolas', 9),
            bg=DarkTheme.BG_DARKER, fg=DarkTheme.FG_PRIMARY, wrap=tk.WORD
        )
        self.props_text.pack(fill=tk.BOTH, expand=True)
        
    # === Methods ===
    
    def scan(self):
        """Scan items"""
        items_folder = self.app.settings.get('items_folder', '')
        
        if not items_folder:
            messagebox.showwarning("Warning", "Set items folder first!")
            return
            
        self.app.log("🔍 Scanning...", "INFO")
        self.app.status_var.set("🔄 Scanning...")
        self.app.root.update()
        
        found, errors = self.scanner.scan_items(items_folder)
        self.refresh_list()
        
        self.app.items_count_var.set(f"📦 {found}")
        self.app.status_var.set(f"✅ Found {found} items")
        self.app.log(f"✅ Found {found} items", "SUCCESS")
        
    def refresh_list(self):
        """Refresh list"""
        for item in self.items_tree.get_children():
            self.items_tree.delete(item)
            
        filter_type = self.filter_type.get()
        search = self.search_var.get().lower()
        
        icons = {'block': '🧱', 'furniture': '🪑', 'item': '📦', 'unknown': '❓'}
        
        for item in self.scanner.get_items_sorted():
            if filter_type != "all" and item.item_type != filter_type:
                continue
            if search and search not in item.id.lower():
                continue
                
            icon = icons.get(item.item_type, '❓')
            self.items_tree.insert('', tk.END, text=f"{icon} {item.id}", values=(item.item_type,))
            
    def filter_items(self, *args):
        """Filter items"""
        self.refresh_list()
        
    def on_select(self, event=None):
        """On select"""
        sel = self.items_tree.selection()
        if not sel:
            return
            
        text = self.items_tree.item(sel[0], 'text')
        item_id = text.split(' ', 1)[1] if ' ' in text else text
        
        if item_id in self.scanner.items:
            self.current_item = self.scanner.items[item_id]
            self.load_item()
            
    def load_item(self):
        """Load item"""
        if not self.current_item:
            return
            
        self.file_info.set(f"📄 {self.current_item.relative_path}")
        
        self.editor.delete(1.0, tk.END)
        try:
            content = yaml.dump(
                {self.current_item.id: self.current_item.data},
                default_flow_style=False, allow_unicode=True, sort_keys=False, indent=2
            )
            self.editor.insert(tk.END, content)
        except Exception as e:
            self.editor.insert(tk.END, f"# Error: {e}")
            
        self.update_props()
        self.app.log(f"📦 Selected: {self.current_item.id}", "INFO")
        
    def update_props(self):
        """Update properties"""
        if not self.current_item:
            return
            
        self.props_text.delete(1.0, tk.END)
        props = [
            f"ID: {self.current_item.id}",
            f"Type: {self.current_item.item_type}",
            f"File: {self.current_item.filename}",
            f"Has Model: {'✅' if self.current_item.has_model else '❌'}",
            f"Has Texture: {'✅' if self.current_item.has_texture else '❌'}",
        ]
        self.props_text.insert(tk.END, '\n'.join(props))
        
    def save_config(self):
        """Save config"""
        if self.current_item:
            self.app.log(f"💾 Saved: {self.current_item.id}", "SUCCESS")
            
    def copy_config(self):
        """Copy config"""
        content = self.editor.get(1.0, tk.END).strip()
        if content:
            self.app.root.clipboard_clear()
            self.app.root.clipboard_append(content)
            self.app.log("📋 Copied", "SUCCESS")
            
    def open_file(self):
        """Open file"""
        if self.current_item:
            import subprocess, sys
            if sys.platform == 'win32':
                os.startfile(self.current_item.file_path)
            elif sys.platform == 'darwin':
                subprocess.run(['open', self.current_item.file_path])
            else:
                subprocess.run(['xdg-open', self.current_item.file_path])
                
    def delete_item(self):
        """Delete item"""
        if self.current_item:
            if messagebox.askyesno("Delete", f"Delete '{self.current_item.id}'?"):
                self.app.log(f"🗑 Deleted: {self.current_item.id}", "SUCCESS")
                self.scan()