"""
Панель управления предметами
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import os
import sys
import yaml
import shutil
import subprocess
from pathlib import Path
from datetime import datetime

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
        # Main paned window
        main_paned = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        main_paned.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Left sidebar - items list
        sidebar = ttk.Frame(main_paned, width=300)
        main_paned.add(sidebar, weight=1)
        self.create_sidebar(sidebar)
        
        # Center - editor and config
        center_frame = ttk.Frame(main_paned)
        main_paned.add(center_frame, weight=3)
        self.create_center(center_frame)
        
        # Right - preview and file info
        right_frame = ttk.Frame(main_paned, width=320)
        main_paned.add(right_frame, weight=1)
        self.create_right_panel(right_frame)
        
    def create_sidebar(self, parent):
        """Sidebar with items list"""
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
        self.items_tree.column('#0', width=220)
        self.items_tree.column('type', width=50)
        
        sb = ttk.Scrollbar(tree_frame, command=self.items_tree.yview)
        self.items_tree.config(yscrollcommand=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.items_tree.pack(fill=tk.BOTH, expand=True)
        
        self.items_tree.bind('<<TreeviewSelect>>', self.on_select)
        self.items_tree.bind('<Delete>', lambda e: self.delete_item())
        
        # Info
        self.file_info = tk.StringVar(value="Select item")
        ttk.Label(parent, textvariable=self.file_info, style='Secondary.TLabel').pack(fill=tk.X, pady=(5, 0))
        
        # Actions
        actions = ttk.Frame(parent)
        actions.pack(fill=tk.X, pady=5)
        
        ttk.Button(actions, text="📂 Open File", command=self.open_file, width=10).pack(side=tk.LEFT, padx=1)
        ttk.Button(actions, text="🗑 Delete Key", command=self.delete_item, width=10).pack(side=tk.LEFT, padx=1)
        ttk.Button(actions, text="🗑️ Delete File", command=self.delete_file, width=10).pack(side=tk.LEFT, padx=1)
        
    def create_center(self, parent):
        """Center panel - config editor and path settings"""
        nb = ttk.Notebook(parent)
        nb.pack(fill=tk.BOTH, expand=True)
        
        # Tab 1: Config Editor
        tab_config = ttk.Frame(nb, padding=5)
        nb.add(tab_config, text="📝 Configuration")
        self.create_config_tab(tab_config)
        
        # Tab 2: Path Settings
        tab_paths = ttk.Frame(nb, padding=5)
        nb.add(tab_paths, text="⚙️ Path Settings")
        self.create_paths_tab(tab_paths)
        
    def create_config_tab(self, parent):
        """Config editor tab"""
        toolbar = ttk.Frame(parent)
        toolbar.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(toolbar, text="📄 YAML Configuration", style='Header.TLabel').pack(side=tk.LEFT)
        
        btns = ttk.Frame(toolbar)
        btns.pack(side=tk.RIGHT)
        ttk.Button(btns, text="👁 Info", command=self.show_info, width=8).pack(side=tk.LEFT, padx=1)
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
        
    def create_paths_tab(self, parent):
        """Path settings tab"""
        # Items folder
        items_frame = ttk.LabelFrame(parent, text=" 📁 Items Folder ", padding=10)
        items_frame.pack(fill=tk.X, pady=5)
        
        self.items_path_var = tk.StringVar()
        items_entry = ttk.Entry(items_frame, textvariable=self.items_path_var)
        items_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        ttk.Button(items_frame, text="Browse...", command=self.browse_items).pack(side=tk.RIGHT)
        
        # Pack folder
        pack_frame = ttk.LabelFrame(parent, text=" 🎨 Pack Folder ", padding=10)
        pack_frame.pack(fill=tk.X, pady=5)
        
        self.pack_path_var = tk.StringVar()
        pack_entry = ttk.Entry(pack_frame, textvariable=self.pack_path_var)
        pack_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        ttk.Button(pack_frame, text="Browse...", command=self.browse_pack).pack(side=tk.RIGHT)
        
        # Model template
        model_frame = ttk.LabelFrame(parent, text=" 🧊 Model Template ", padding=10)
        model_frame.pack(fill=tk.X, pady=5)
        
        self.model_template_var = tk.StringVar(value="assets/{namespace}/models/{path}.json")
        ttk.Entry(model_frame, textvariable=self.model_template_var).pack(fill=tk.X, expand=True)
        ttk.Label(model_frame, text="{path} will be replaced with config path", 
                 style='Secondary.TLabel').pack(pady=(5, 0))
        
        # Texture template
        texture_frame = ttk.LabelFrame(parent, text=" 🖼 Texture Template ", padding=10)
        texture_frame.pack(fill=tk.X, pady=5)
        
        self.texture_template_var = tk.StringVar(value="assets/{namespace}/textures/{path}.png")
        ttk.Entry(texture_frame, textvariable=self.texture_template_var).pack(fill=tk.X, expand=True)
        ttk.Label(texture_frame, text="{path} will be replaced with config path", 
                 style='Secondary.TLabel').pack(pady=(5, 0))
        
        # Buttons
        btn_frame = ttk.Frame(parent)
        btn_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(btn_frame, text="🔄 Reset Templates", command=self.reset_templates).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="💾 Save Settings", command=self.save_path_settings, style='Accent.TButton').pack(side=tk.RIGHT, padx=5)
        
        # Load current settings
        self.load_path_settings()
        
    def create_right_panel(self, parent):
        """Right panel - preview and file operations"""
        nb = ttk.Notebook(parent)
        nb.pack(fill=tk.BOTH, expand=True)
        
        # Tab 1: Texture Preview
        tab_tex = ttk.Frame(nb, padding=5)
        nb.add(tab_tex, text="🖼 Texture")
        self.create_texture_tab(tab_tex)
        
        # Tab 2: Model/Block Preview
        tab_block = ttk.Frame(nb, padding=5)
        nb.add(tab_block, text="🧊 Model")
        self.create_model_tab(tab_block)
        
        # Tab 3: Properties
        tab_props = ttk.Frame(nb, padding=5)
        nb.add(tab_props, text="📋 Properties")
        self.create_properties_tab(tab_props)
        
        # Tab 4: File Links
        tab_files = ttk.Frame(nb, padding=5)
        nb.add(tab_files, text="📂 Files")
        self.create_files_tab(tab_files)
        
    def create_texture_tab(self, parent):
        """Texture preview tab"""
        self.tex_canvas = tk.Canvas(parent, width=256, height=256, bg=DarkTheme.BG_DARKER, highlightthickness=0)
        self.tex_canvas.pack(pady=10)
        
        self.tex_info = tk.StringVar(value="No texture")
        ttk.Label(parent, textvariable=self.tex_info, style='Secondary.TLabel').pack()
        
        ttk.Button(parent, text="📂 Open Texture", command=self.open_texture, width=15).pack(pady=5)
        
    def create_model_tab(self, parent):
        """Model preview tab"""
        self.model_canvas = tk.Canvas(parent, width=256, height=256, bg='#1a1a2e', highlightthickness=0)
        self.model_canvas.pack(pady=10)
        
        self.model_info = tk.StringVar(value="No model")
        ttk.Label(parent, textvariable=self.model_info, style='Secondary.TLabel').pack()
        
        ttk.Button(parent, text="📂 Open Model", command=self.open_model, width=15).pack(pady=5)
        
    def create_properties_tab(self, parent):
        """Properties tab"""
        self.props_text = scrolledtext.ScrolledText(
            parent, font=('Consolas', 9),
            bg=DarkTheme.BG_DARKER, fg=DarkTheme.FG_PRIMARY, wrap=tk.WORD
        )
        self.props_text.pack(fill=tk.BOTH, expand=True)
        
    def create_files_tab(self, parent):
        """File links tab"""
        self.files_text = scrolledtext.ScrolledText(
            parent, font=('Consolas', 9),
            bg=DarkTheme.BG_DARKER, fg=DarkTheme.FG_PRIMARY, wrap=tk.WORD
        )
        self.files_text.pack(fill=tk.BOTH, expand=True)
        
        btn_frame = ttk.Frame(parent)
        btn_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(btn_frame, text="📂 Open Texture", command=self.open_texture, width=12).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="🧊 Open Model", command=self.open_model, width=12).pack(side=tk.LEFT, padx=2)
        
    # === Path Settings Methods ===
    
    def load_path_settings(self):
        """Load path settings from app settings"""
        self.items_path_var.set(self.app.settings.get('items_folder', ''))
        self.pack_path_var.set(self.app.settings.get('pack_folder', ''))
        self.model_template_var.set(self.app.settings.get('model_template', 'assets/{namespace}/models/{path}.json'))
        self.texture_template_var.set(self.app.settings.get('texture_template', 'assets/{namespace}/textures/{path}.png'))
        
    def save_path_settings(self):
        """Save path settings"""
        self.app.settings['items_folder'] = self.items_path_var.get()
        self.app.settings['pack_folder'] = self.pack_path_var.get()
        self.app.settings['model_template'] = self.model_template_var.get()
        self.app.settings['texture_template'] = self.texture_template_var.get()
        self.app.save_settings()
        self.app.log("⚙️ Path settings saved", "SUCCESS")
        messagebox.showinfo("Settings", "Path settings saved successfully!")
        
    def browse_items(self):
        """Browse for items folder"""
        folder = filedialog.askdirectory(title="Select Items Folder")
        if folder:
            self.items_path_var.set(folder)
            
    def browse_pack(self):
        """Browse for pack folder"""
        folder = filedialog.askdirectory(title="Select Pack Folder")
        if folder:
            self.pack_path_var.set(folder)
            
    def reset_templates(self):
        """Reset templates to defaults"""
        self.model_template_var.set("assets/{namespace}/models/{path}.json")
        self.texture_template_var.set("assets/{namespace}/textures/{path}.png")
        self.app.log("🔄 Templates reset to defaults", "INFO")
        
    # === Scan Methods ===
    
    def scan(self):
        """Scan items folder"""
        items_folder = self.items_path_var.get().strip()
        
        if not items_folder:
            messagebox.showwarning("Warning", "Please set items folder first!")
            return
            
        if not os.path.exists(items_folder):
            messagebox.showerror("Error", f"Items folder not found:\n{items_folder}")
            return
        
        self.app.log(f"🔍 Scanning: {items_folder}", "INFO")
        self.app.status_var.set("🔄 Scanning...")
        self.app.root.update()
        
        found, errors = self.scanner.scan_items(items_folder)
        self.refresh_list()
        
        self.app.items_count_var.set(f"📦 {found}")
        status_msg = f"✅ Found {found} items" + (f", {errors} errors" if errors else "")
        self.app.status_var.set(status_msg)
        self.app.log(status_msg, "SUCCESS" if not errors else "WARN")
        
        if errors:
            for err in self.scanner.scan_errors[:5]:
                self.app.log(err, "ERROR")
                
    def refresh_list(self):
        """Refresh items list"""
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
        """Filter items list"""
        self.refresh_list()
        
    def on_select(self, event=None):
        """On item select"""
        sel = self.items_tree.selection()
        if not sel:
            return
            
        text = self.items_tree.item(sel[0], 'text')
        item_id = text.split(' ', 1)[1] if ' ' in text else text
        
        if item_id in self.scanner.items:
            self.current_item = self.scanner.items[item_id]
            self.load_item()
            
    def load_item(self):
        """Load item into editor"""
        if not self.current_item:
            return
            
        self.file_info.set(f"📄 {self.current_item.relative_path}")
        
        # Load YAML into editor
        self.editor.delete(1.0, tk.END)
        try:
            content = yaml.dump(
                {self.current_item.id: self.current_item.data},
                default_flow_style=False, allow_unicode=True, sort_keys=False, indent=2
            )
            self.editor.insert(tk.END, content)
        except Exception as e:
            self.editor.insert(tk.END, f"# Error: {e}")
            
        # Update properties
        self.update_properties()
        self.update_files_info()
        self.update_preview()
        
        self.app.log(f"📦 Selected: {self.current_item.id}", "INFO")
        
    def update_properties(self):
        """Update properties panel"""
        if not self.current_item:
            return
            
        self.props_text.delete(1.0, tk.END)
        
        data = self.current_item.data
        props = [
            f"{'='*40}",
            f"ID: {self.current_item.id}",
            f"Type: {self.current_item.item_type}",
            f"File: {self.current_item.filename}",
            f"Path: {self.current_item.relative_path}",
            f"{'='*40}",
            "",
            "📦 PACK SETTINGS:",
            f"  Has Model: {'✅' if self.current_item.has_model else '❌'}",
            f"  Has Texture: {'✅' if self.current_item.has_texture else '❌'}",
        ]
        
        # Extract model path
        model_path = data.get('Pack', {}).get('model', '')
        if model_path:
            props.append(f"  Model: {model_path}")
            
        # Extract texture path
        texture_data = data.get('Pack', {}).get('texture', {})
        if isinstance(texture_data, dict):
            tex_path = texture_data.get('texture', {}).get('textures', {}).get('all', '')
            if tex_path:
                props.append(f"  Texture: {tex_path}")
        elif isinstance(texture_data, str):
            props.append(f"  Texture: {texture_data}")
            
        # Display name
        display = data.get('itemname', data.get('displayname', 'N/A'))
        props.extend(["", f"🏷️ DISPLAY:", f"  Name: {display}"])
        
        # Lore
        lore = data.get('lore', [])
        if lore:
            props.append(f"  Lore: {len(lore)} lines")
            
        self.props_text.insert(tk.END, '\n'.join(props))
        
    def update_files_info(self):
        """Update files info panel"""
        if not self.current_item:
            return
            
        self.files_text.delete(1.0, tk.END)
        
        pack_folder = self.pack_path_var.get().strip()
        model_template = self.model_template_var.get()
        texture_template = self.texture_template_var.get()
        
        data = self.current_item.data
        files_info = [f"{'='*40}\nFILE PATHS\n{'='*40}\n"]
        
        # Model path
        model_config = data.get('Pack', {}).get('model', '')
        if model_config:
            # Try to build path from template
            namespace = "minecraft"
            path = model_config
            
            model_path = model_template.replace('{namespace}', namespace).replace('{path}', path)
            full_model_path = os.path.join(pack_folder, model_path) if pack_folder else model_path
            
            files_info.append(f"🧊 MODEL:")
            files_info.append(f"  Config: {model_config}")
            files_info.append(f"  Template: {model_template}")
            files_info.append(f"  Full Path: {full_model_path}")
            files_info.append(f"  Exists: {'✅' if os.path.exists(full_model_path) else '❌'}")
            files_info.append("")
            
        # Texture path
        texture_data = data.get('Pack', {}).get('texture', {})
        if isinstance(texture_data, dict):
            tex_config = texture_data.get('texture', {}).get('textures', {}).get('all', '')
        else:
            tex_config = texture_data
            
        if tex_config:
            namespace = "minecraft"
            path = tex_config
            
            tex_path = texture_template.replace('{namespace}', namespace).replace('{path}', path)
            full_tex_path = os.path.join(pack_folder, tex_path) if pack_folder else tex_path
            
            files_info.append(f"🖼 TEXTURE:")
            files_info.append(f"  Config: {tex_config}")
            files_info.append(f"  Template: {texture_template}")
            files_info.append(f"  Full Path: {full_tex_path}")
            files_info.append(f"  Exists: {'✅' if os.path.exists(full_tex_path) else '❌'}")
            
        self.files_text.insert(tk.END, '\n'.join(files_info))
        
    def update_preview(self):
        """Update preview canvases"""
        pack_folder = self.pack_path_var.get().strip()
        model_template = self.model_template_var.get()
        texture_template = self.texture_template_var.get()
        
        data = self.current_item.data
        
        # Clear previews
        self.tex_canvas.delete("all")
        self.model_canvas.delete("all")
        
        # Check texture
        texture_data = data.get('Pack', {}).get('texture', {})
        if isinstance(texture_data, dict):
            tex_config = texture_data.get('texture', {}).get('textures', {}).get('all', '')
        else:
            tex_config = texture_data
            
        if tex_config and pack_folder:
            namespace = "minecraft"
            path = tex_config
            tex_path = texture_template.replace('{namespace}', namespace).replace('{path}', path)
            full_tex_path = os.path.join(pack_folder, tex_path)
            
            if os.path.exists(full_tex_path):
                self.tex_info.set(f"✅ {tex_config}")
                try:
                    from PIL import Image, ImageTk
                    img = Image.open(full_tex_path)
                    img = img.resize((256, 256), Image.Resampling.LANCZOS)
                    self.preview_img = ImageTk.PhotoImage(img)
                    self.tex_canvas.create_image(128, 128, image=self.preview_img)
                except Exception as e:
                    self.tex_info.set(f"❌ Error: {e}")
            else:
                self.tex_info.set(f"❌ Not found: {tex_config}")
        else:
            self.tex_info.set("No texture configured")
            
        # Check model
        model_config = data.get('Pack', {}).get('model', '')
        if model_config and pack_folder:
            namespace = "minecraft"
            path = model_config
            model_path = model_template.replace('{namespace}', namespace).replace('{path}', path)
            full_model_path = os.path.join(pack_folder, model_path)
            
            if os.path.exists(full_model_path):
                self.model_info.set(f"✅ {model_config}")
                # Draw simple cube representation
                self.draw_cube_preview()
            else:
                self.model_info.set(f"❌ Not found: {model_config}")
        else:
            self.model_info.set("No model configured")
            
    def draw_cube_preview(self):
        """Draw simple cube preview"""
        self.model_canvas.delete("all")
        cx, cy = 128, 128
        size = 60
        
        # Draw isometric cube
        points = [
            (cx, cy - size),
            (cx + size * 0.866, cy - size * 0.5),
            (cx + size * 0.866, cy + size * 0.5),
            (cx, cy + size),
            (cx - size * 0.866, cy + size * 0.5),
            (cx - size * 0.866, cy - size * 0.5),
        ]
        
        self.model_canvas.create_polygon(points, outline='#4ec9b0', fill='', width=2)
        self.model_canvas.create_line(cx, cy - size, cx, cy + size, fill='#4ec9b0', width=1)
        self.model_canvas.create_line(cx + size * 0.866, cy - size * 0.5, cx, cy, fill='#4ec9b0', width=1)
        self.model_canvas.create_line(cx - size * 0.866, cy - size * 0.5, cx, cy, fill='#4ec9b0', width=1)
        
    def show_info(self):
        """Show item info"""
        if self.current_item:
            self.update_properties()
            self.app.log(f"👁 Info displayed for: {self.current_item.id}", "INFO")
            
    def save_config(self):
        """Save config changes"""
        if not self.current_item:
            return
            
        try:
            content = self.editor.get(1.0, tk.END).strip()
            data = yaml.safe_load(content)
            
            if data and self.current_item.id in data:
                # Read original file
                with open(self.current_item.file_path, 'r', encoding='utf-8') as f:
                    original = yaml.safe_load(f)
                    
                # Update only this item
                original[self.current_item.id] = data[self.current_item.id]
                
                # Write back
                with open(self.current_item.file_path, 'w', encoding='utf-8') as f:
                    yaml.dump(original, f, default_flow_style=False, allow_unicode=True, sort_keys=False, indent=2)
                    
                self.app.log(f"💾 Saved: {self.current_item.id}", "SUCCESS")
                self.scan()  # Refresh
            else:
                messagebox.showerror("Error", "Invalid YAML or missing item key")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save: {e}")
            self.app.log(f"❌ Save error: {e}", "ERROR")
            
    def copy_config(self):
        """Copy config to clipboard"""
        content = self.editor.get(1.0, tk.END).strip()
        if content:
            self.app.root.clipboard_clear()
            self.app.root.clipboard_append(content)
            self.app.log("📋 Copied to clipboard", "SUCCESS")
            
    def open_file(self):
        """Open YAML file"""
        if self.current_item:
            try:
                if sys.platform == 'win32':
                    os.startfile(self.current_item.file_path)
                elif sys.platform == 'darwin':
                    subprocess.run(['open', self.current_item.file_path])
                else:
                    subprocess.run(['xdg-open', self.current_item.file_path])
                self.app.log(f"📂 Opened: {self.current_item.file_path}", "SUCCESS")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to open file: {e}")
                
    def open_texture(self):
        """Open texture file"""
        if not self.current_item:
            return
            
        pack_folder = self.pack_path_var.get().strip()
        texture_template = self.texture_template_var.get()
        
        data = self.current_item.data
        texture_data = data.get('Pack', {}).get('texture', {})
        if isinstance(texture_data, dict):
            tex_config = texture_data.get('texture', {}).get('textures', {}).get('all', '')
        else:
            tex_config = texture_data
            
        if not tex_config:
            messagebox.showinfo("Info", "No texture configured for this item")
            return
            
        namespace = "minecraft"
        path = tex_config
        tex_path = texture_template.replace('{namespace}', namespace).replace('{path}', path)
        full_tex_path = os.path.join(pack_folder, tex_path) if pack_folder else tex_path
        
        if os.path.exists(full_tex_path):
            try:
                if sys.platform == 'win32':
                    os.startfile(full_tex_path)
                elif sys.platform == 'darwin':
                    subprocess.run(['open', full_tex_path])
                else:
                    subprocess.run(['xdg-open', full_tex_path])
                self.app.log(f"🖼 Opened texture: {full_tex_path}", "SUCCESS")
            except Exception as e:
                self.show_file_not_found_dialog("Texture", full_tex_path, [full_tex_path])
        else:
            self.show_file_not_found_dialog("Texture", tex_config, [full_tex_path])
            
    def open_model(self):
        """Open model file"""
        if not self.current_item:
            return
            
        pack_folder = self.pack_path_var.get().strip()
        model_template = self.model_template_var.get()
        
        data = self.current_item.data
        model_config = data.get('Pack', {}).get('model', '')
        
        if not model_config:
            messagebox.showinfo("Info", "No model configured for this item")
            return
            
        namespace = "minecraft"
        path = model_config
        model_path = model_template.replace('{namespace}', namespace).replace('{path}', path)
        full_model_path = os.path.join(pack_folder, model_path) if pack_folder else model_path
        
        if os.path.exists(full_model_path):
            try:
                if sys.platform == 'win32':
                    os.startfile(full_model_path)
                elif sys.platform == 'darwin':
                    subprocess.run(['open', full_model_path])
                else:
                    subprocess.run(['xdg-open', full_model_path])
                self.app.log(f"🧊 Opened model: {full_model_path}", "SUCCESS")
            except Exception as e:
                self.show_file_not_found_dialog("Model", full_model_path, [full_model_path])
        else:
            self.show_file_not_found_dialog("Model", model_config, [full_model_path])
            
    def show_file_not_found_dialog(self, file_type, config_path, checked_paths):
        """Show dialog when file not found"""
        dialog = tk.Toplevel(self.app.root)
        dialog.title(f"❌ {file_type} Not Found")
        dialog.geometry("500x300")
        dialog.transient(self.app.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text=f"{file_type} not found!", font=('Segoe UI', 12, 'bold')).pack(pady=10)
        ttk.Label(dialog, text=f"Config path: {config_path}", style='Secondary.TLabel').pack()
        
        text = scrolledtext.ScrolledText(dialog, height=10, font=('Consolas', 9))
        text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        text.insert(tk.END, "Checked paths:\n\n")
        for path in checked_paths:
            text.insert(tk.END, f"❌ {path}\n")
            
        btn_frame = ttk.Frame(dialog)
        btn_frame.pack(pady=10)
        
        def copy_log():
            self.app.root.clipboard_clear()
            self.app.root.clipboard_append('\n'.join(checked_paths))
            self.app.log("📋 Copied paths to clipboard", "SUCCESS")
            dialog.destroy()
            
        ttk.Button(btn_frame, text="📋 Copy Log", command=copy_log).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="✕ Close", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
        
    def delete_item(self):
        """Delete item key from YAML file"""
        if not self.current_item:
            return
            
        if not messagebox.askyesno("Delete Item", 
            f"Delete item '{self.current_item.id}' from file?\n\n"
            f"This will remove only the item key, not the entire file."):
            return
            
        try:
            # Read file
            with open(self.current_item.file_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
                
            # Remove item key
            if self.current_item.id in data:
                del data[self.current_item.id]
                
            # Write back if there are other items
            if data:
                with open(self.current_item.file_path, 'w', encoding='utf-8') as f:
                    yaml.dump(data, f, default_flow_style=False, allow_unicode=True, sort_keys=False, indent=2)
            else:
                # Empty file - optionally delete it
                os.remove(self.current_item.file_path)
                self.app.log(f"🗑️ Empty file removed: {self.current_item.filename}", "SUCCESS")
                
            self.app.log(f"🗑 Deleted item: {self.current_item.id}", "SUCCESS")
            self.current_item = None
            self.scan()  # Refresh list
            self.editor.delete(1.0, tk.END)
            self.file_info.set("Item deleted")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete item: {e}")
            self.app.log(f"❌ Delete error: {e}", "ERROR")
            
    def delete_file(self):
        """Delete entire YAML file"""
        if not self.current_item:
            return
            
        # Double confirmation
        if not messagebox.askyesno("Delete File - CONFIRM", 
            f"⚠️ WARNING: This will delete the ENTIRE file!\n\n"
            f"File: {self.current_item.filename}\n"
            f"Path: {self.current_item.relative_path}\n\n"
            f"All items in this file will be lost!\n\n"
            f"Are you ABSOLUTELY sure?", icon='warning'):
            return
            
        if not messagebox.askyesno("FINAL CONFIRMATION",
            f"🚨 FINAL WARNING 🚨\n\n"
            f"You are about to permanently delete:\n{self.current_item.file_path}\n\n"
            f"This action CANNOT be undone!\n\n"
            f"Click YES to confirm deletion:"):
            return
            
        try:
            # Create backup
            backup_dir = os.path.join(self.app.app_dir, 'backups', 'deleted_files')
            os.makedirs(backup_dir, exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"{self.current_item.filename}_{timestamp}"
            shutil.copy2(self.current_item.file_path, os.path.join(backup_dir, backup_name))
            
            # Delete file
            os.remove(self.current_item.file_path)
            
            self.app.log(f"🗑️ File deleted: {self.current_item.filename} (backup: {backup_name})", "WARN")
            self.current_item = None
            self.scan()  # Refresh list
            self.editor.delete(1.0, tk.END)
            self.file_info.set("File deleted")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete file: {e}")
            self.app.log(f"❌ Delete file error: {e}", "ERROR")