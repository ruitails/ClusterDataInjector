"""
Status display for ClusterDataInjector.

This module handles displaying application status including:
- Status bar
- Connection status
- Error messages
- Progress indicators
"""

import tkinter as tk
from tkinter import ttk
from typing import Optional


class StatusDisplay:
    """Status display component."""
    
    def __init__(self, parent: tk.Widget) -> None:
        """Initialize status display."""
        self.parent = parent
        
        # Create status bar
        self.status_var = tk.StringVar(value="Ready")
        self.status_bar = ttk.Label(parent, textvariable=self.status_var, anchor="w")
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)
    
    def set_status(self, message: str) -> None:
        """Set status message."""
        self.status_var.set(message)
    
    def get_status(self) -> str:
        """Get current status message."""
        return self.status_var.get()
