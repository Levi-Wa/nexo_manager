"""
Панель создания
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Dict, Any
import yaml
import os

from ui.theme import DarkTheme

class CreatorPanel(ttk.Frame):
    """Панель создания"""
    
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.current_type = tk.StringVar(value='item')
        self.form_fields: Dict[str, tk.Variable] = {}
        
        self.create_ui()
        
    def create_ui(self):
        """UI"""
        main = ttk.Frame(self, padding=20)
        main.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main, text="✨ Create New Element", style='Header.TLabel').pack(pady=(0, 20))
        
        # Type selection
        type_frame = ttk.LabelFrame(main, text=" Select Type ", padding=15)
        type_frame.pack(fill=tk.X, pady=(0, 20))
        
        types = ttk.Frame(type_frame)
        types.pack()
        
        for text, val in [("📦 Item", "item"), ("🧱 Block", "block"), ("🪑 Furniture", "furniture"), ("🔤 Glyph", "glyph")]:
            ttk.Radiobutton(types, text=text, variable=self.current_type, value=val,
                           command=self.on_type_change).pack(side=tk.LEFT, padx=15)
        
        # Form
        self.form_frame = ttk.LabelFrame(main, text=" Configuration ", padding=15)
        self.form_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        self.fields_container = ttk.Frame(self.form_frame)
        self.fields_container.pack(fill=tk.BOTH, expand=True)
        
        # Buttons
        btns = ttk.Frame(main)
        btns.pack(fill=tk.X)
        
        ttk.Button(btns, text="🔄 Reset", command=self.reset_form, width=12).pack(side=tk.LEFT, padx=5)
        ttk.Button(btns, text="👁 Preview", command=self.preview, width=12).pack(side=tk.LEFT, padx=5)
        ttk.Button(btns, text="✨ Create", command=self.create, style='Accent.TButton', width=15).pack(side=tk.RIGHT, padx=5)
        
        self.load_form('item')
        
    def on_type_change(self):
        """Type change"""
        self.load_form(self.current_type.get())
        
    def load_form(self, element_type: str):
        """Load form"""
        for w in self.fields_container.winfo_children():
            w.destroy()
        self.form_fields.clear()
        
        if element_type == 'item':
            fields = [
                ("ID *", "id", "my_item", "Unique identifier"),
                ("Display Name", "itemname", "<gray>My Item", "Display name"),
                ("Material", "material", "PAPER", "Base material"),
                ("Texture", "texture", "custom/my_item", "Texture path"),
            ]
        elif element_type == 'block':
            fields = [
                ("ID *", "id", "my_block", "Unique identifier"),
                ("Display Name", "itemname", "<gray>My Block", "Display name"),
                ("Material", "material", "PAPER", "Base material"),
                ("Custom Variation", "custom_variation", "1", "Block variation (0-799)"),
                ("Model", "model", "custom/my_block", "Model path"),
            ]
        elif element_type == 'furniture':
            fields = [
                ("ID *", "id", "my_furniture", "Unique identifier"),
                ("Display Name", "itemname", "<gray>My Furniture", "Display name"),
                ("Material", "material", "PAPER", "Base material"),
                ("Model *", "model", "custom/my_furniture", "Model path"),
            ]
        else:  # glyph
            fields = [
                ("ID *", "id", "my_emoji", "Unique identifier"),
                ("Texture *", "texture", "custom/emojis/my_emoji", "Texture path"),
                ("Height", "height", "16", "Glyph height"),
                ("Ascent", "ascent", "8", "Vertical offset"),
            ]
            
        for label, key, default, hint in fields:
            frame = ttk.Frame(self.fields_container)
            frame.pack(fill=tk.X, pady=5)
            
            ttk.Label(frame, text=label, width=18, anchor=tk.W).pack(side=tk.LEFT)
            
            self.form_fields[key] = tk.StringVar(value=default)
            ttk.Entry(frame, textvariable=self.form_fields[key], width=40).pack(side=tk.LEFT, padx=5)
            ttk.Label(frame, text=hint, style='Secondary.TLabel').pack(side=tk.LEFT, padx=10)
            
    def reset_form(self):
        """Reset"""
        self.load_form(self.current_type.get())
        
    def preview(self):
        """Preview"""
        config = self.build_config()
        if not config:
            return
            
        yaml_str = yaml.dump(config, default_flow_style=False, allow_unicode=True, sort_keys=False, indent=2)
        
        win = tk.Toplevel(self.app.root)
        win.title("Preview")
        win.geometry("600x400")
        win.configure(bg=DarkTheme.BG_DARK)
        
        from tkinter import scrolledtext
        text = scrolledtext.ScrolledText(win, font=('Consolas', 10), bg=DarkTheme.BG_DARKER, fg=DarkTheme.FG_PRIMARY)
        text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        text.insert(tk.END, yaml_str)
        
        ttk.Button(win, text="Close", command=win.destroy).pack(pady=10)
        
    def build_config(self) -> Dict[str, Any]:
        """Build config"""
        item_id = self.form_fields.get('id', tk.StringVar()).get().strip()
        if not item_id:
            messagebox.showerror("Error", "ID is required!")
            return {}
            
        element_type = self.current_type.get()
        
        if element_type == 'item':
            return {item_id: {
                'itemname': self.form_fields['itemname'].get(),
                'material': self.form_fields['material'].get().upper(),
                'Pack': {'generate_model': True, 'texture': self.form_fields['texture'].get()}
            }}
        elif element_type == 'block':
            return {item_id: {
                'itemname': self.form_fields['itemname'].get(),
                'material': self.form_fields['material'].get().upper(),
                'Pack': {'generate_model': True, 'parent_model': 'block/cube_all'},
                'Mechanics': {'noteblock': {
                    'custom_variation': int(self.form_fields['custom_variation'].get() or 1),
                    'model': self.form_fields['model'].get()
                }},
                'textures': {'all': self.form_fields['model'].get()}
            }}
        elif element_type == 'furniture':
            return {item_id: {
                'itemname': self.form_fields['itemname'].get(),
                'material': self.form_fields['material'].get().upper(),
                'Pack': {'generate_model': False, 'model': self.form_fields['model'].get()},
                'Mechanics': {'furniture': {'barrier_hitbox': {'width': 1.0, 'height': 1.0}}}
            }}
        else:  # glyph
            return {item_id: {
                'texture': self.form_fields['texture'].get(),
                'height': int(self.form_fields['height'].get() or 16),
                'ascent': int(self.form_fields['ascent'].get() or 8),
                'font': 'minecraft:default'
            }}
            
    def create(self):
        """Create"""
        config = self.build_config()
        if not config:
            return
            
        item_id = list(config.keys())[0]
        element_type = self.current_type.get()
        
        folder = self.app.settings.get('glyphs_folder' if element_type == 'glyph' else 'items_folder', '')
        
        if not folder:
            messagebox.showerror("Error", "Set folder first!")
            return
            
        filename = filedialog.asksaveasfilename(
            initialdir=folder, initialfile=f"{item_id}.yml",
            defaultextension=".yml", filetypes=[("YAML", "*.yml")]
        )
        
        if not filename:
            return
            
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                yaml.dump(config, f, default_flow_style=False, allow_unicode=True, sort_keys=False, indent=2)
                
            self.app.log(f"✨ Created: {item_id}", "SUCCESS")
            messagebox.showinfo("Success", f"Created: {item_id}")
            
            if hasattr(self.app, 'items_panel'):
                self.app.items_panel.scan()
                
        except Exception as e:
            self.app.log(f"❌ Error: {e}", "ERROR")
            messagebox.showerror("Error", str(e))