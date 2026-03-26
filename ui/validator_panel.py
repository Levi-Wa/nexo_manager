"""
Панель валидации
"""

import tkinter as tk
from tkinter import ttk, scrolledtext
import webbrowser

from ui.theme import DarkTheme
from core.validator import NexoValidator, Severity

class ValidatorPanel(ttk.Frame):
    """Панель валидации"""
    
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.validator = NexoValidator()
        self.issues = []
        
        self.create_ui()
        
    def create_ui(self):
        """UI"""
        main = ttk.Frame(self, padding=10)
        main.pack(fill=tk.BOTH, expand=True)
        
        # Header
        header = ttk.Frame(main)
        header.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(header, text="🔍 Configuration Validator", style='Header.TLabel').pack(side=tk.LEFT)
        ttk.Button(header, text="🔄 Validate All", command=self.validate_all, style='Accent.TButton').pack(side=tk.RIGHT, padx=5)
        ttk.Button(header, text="📚 Open Docs", command=self.open_docs).pack(side=tk.RIGHT, padx=5)
        
        # Stats
        self.stats_var = tk.StringVar(value="No validation performed")
        ttk.Label(main, textvariable=self.stats_var, style='Secondary.TLabel').pack(fill=tk.X, pady=5)
        
        # Filters
        filters = ttk.Frame(main)
        filters.pack(fill=tk.X, pady=5)
        
        ttk.Label(filters, text="Show:").pack(side=tk.LEFT)
        
        self.show_errors = tk.BooleanVar(value=True)
        self.show_warnings = tk.BooleanVar(value=True)
        self.show_info = tk.BooleanVar(value=False)
        
        ttk.Checkbutton(filters, text="❌ Errors", variable=self.show_errors, command=self.refresh_list).pack(side=tk.LEFT, padx=10)
        ttk.Checkbutton(filters, text="⚠️ Warnings", variable=self.show_warnings, command=self.refresh_list).pack(side=tk.LEFT, padx=10)
        ttk.Checkbutton(filters, text="ℹ️ Info", variable=self.show_info, command=self.refresh_list).pack(side=tk.LEFT, padx=10)
        
        # Tree
        tree_frame = ttk.Frame(main)
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        cols = ('severity', 'item', 'path', 'message')
        self.tree = ttk.Treeview(tree_frame, columns=cols, show='headings')
        
        self.tree.heading('severity', text='Type')
        self.tree.heading('item', text='Item')
        self.tree.heading('path', text='Field')
        self.tree.heading('message', text='Message')
        
        self.tree.column('severity', width=80)
        self.tree.column('item', width=150)
        self.tree.column('path', width=150)
        self.tree.column('message', width=400)
        
        sb = ttk.Scrollbar(tree_frame, command=self.tree.yview)
        self.tree.config(yscrollcommand=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(fill=tk.BOTH, expand=True)
        
        self.tree.bind('<<TreeviewSelect>>', self.on_select)
        
        # Details
        details = ttk.LabelFrame(main, text=" Details ", padding=10)
        details.pack(fill=tk.X, pady=(10, 0))
        
        self.details_text = scrolledtext.ScrolledText(
            details, height=5, font=('Consolas', 9),
            bg=DarkTheme.BG_DARKER, fg=DarkTheme.FG_PRIMARY, wrap=tk.WORD
        )
        self.details_text.pack(fill=tk.X)
        
    def validate_all(self):
        """Validate all"""
        if not hasattr(self.app, 'items_panel'):
            return
            
        scanner = self.app.items_panel.scanner
        
        if not scanner.items:
            self.app.log("⚠️ No items to validate", "WARN")
            return
            
        self.issues.clear()
        errors = warnings = 0
        
        for item_id, item in scanner.items.items():
            item_issues = self.validator.validate_item(item_id, item.data, item.item_type)
            
            for issue in item_issues:
                issue.item_id = item_id
                self.issues.append(issue)
                
                if issue.severity == Severity.ERROR:
                    errors += 1
                elif issue.severity == Severity.WARNING:
                    warnings += 1
                    
        self.stats_var.set(f"Validated {len(scanner.items)} items: {errors} errors, {warnings} warnings")
        self.refresh_list()
        
        self.app.log(f"🔍 Validation: {errors} errors, {warnings} warnings", 
                     "ERROR" if errors else ("WARN" if warnings else "SUCCESS"))
        
    def refresh_list(self):
        """Refresh list"""
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        icons = {Severity.ERROR: "❌", Severity.WARNING: "⚠️", Severity.INFO: "ℹ️"}
        
        for issue in self.issues:
            if issue.severity == Severity.ERROR and not self.show_errors.get():
                continue
            if issue.severity == Severity.WARNING and not self.show_warnings.get():
                continue
            if issue.severity == Severity.INFO and not self.show_info.get():
                continue
                
            self.tree.insert('', tk.END, values=(
                f"{icons.get(issue.severity, '❓')} {issue.severity.value}",
                issue.item_id,
                issue.path,
                issue.message
            ))
            
    def on_select(self, event=None):
        """On select"""
        sel = self.tree.selection()
        if not sel:
            return
            
        item = self.tree.item(sel[0])
        msg = item['values'][3]
        
        for issue in self.issues:
            if issue.message == msg:
                self.show_details(issue)
                break
                
    def show_details(self, issue):
        """Show details"""
        self.details_text.delete(1.0, tk.END)
        
        lines = [
            f"Severity: {issue.severity.value.upper()}",
            f"Path: {issue.path}",
            f"Message: {issue.message}",
        ]
        
        if issue.suggestion:
            lines.append(f"\n💡 Suggestion: {issue.suggestion}")
        if issue.doc_link:
            lines.append(f"📖 Docs: {issue.doc_link}")
            
        self.details_text.insert(tk.END, '\n'.join(lines))
        
    def open_docs(self):
        """Open docs"""
        webbrowser.open("https://docs.nexomc.com/")