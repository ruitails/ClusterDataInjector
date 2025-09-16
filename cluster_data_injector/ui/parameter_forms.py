"""
Parameter forms for ClusterDataInjector.

This module handles building dynamic parameter input forms based on
configuration including sliders, dropdowns, radio buttons, and text inputs.
"""

import tkinter as tk
from tkinter import ttk
from typing import Any, Dict, Tuple


class ParameterFormBuilder:
    """Builds dynamic parameter input forms."""
    
    def __init__(self, parent: ttk.Widget, parameters: Dict[str, Dict[str, Any]]) -> None:
        """Initialize parameter form builder."""
        self.parent = parent
        self.parameters = parameters
        
        # Create notebook for parameter tabs
        self.notebook = ttk.Notebook(parent)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        
        # Store tab variables
        self.tab_vars: Dict[str, Dict[str, tk.Variable]] = {}
        
        # Build forms
        self._build_forms()
    
    def _build_forms(self) -> None:
        """Build parameter forms for all tabs."""
        for tab_name, fields in self.parameters.items():
            frame = ttk.Frame(self.notebook)
            self.notebook.add(frame, text=tab_name)

            row = 0
            self.tab_vars[tab_name] = {}
            
            for field_name, field_def in fields.items():
                self._create_field(frame, field_name, field_def, row)
                row += 1
    
    def _create_field(self, parent: ttk.Widget, field_name: str, field_def: Dict[str, Any], row: int) -> None:
        """Create a single parameter field."""
        # Create label
        label = ttk.Label(parent, text=field_name)
        label.grid(row=row, column=0, padx=8, pady=4, sticky="w")

        # Get field type
        ftype = field_def.get("type", "string")
        
        if ftype.lower() in {"int", "float", "string", "char"}:
            self._create_numeric_field(parent, field_name, field_def, row)
        elif ftype.lower() == "bool":
            self._create_boolean_field(parent, field_name, field_def, row)
        elif ftype.lower().startswith("choice"):
            self._create_choice_field(parent, field_name, field_def, row)
        else:
            self._create_text_field(parent, field_name, field_def, row)
    
    def _create_numeric_field(self, parent: ttk.Widget, field_name: str, field_def: Dict[str, Any], row: int) -> None:
        """Create numeric field (int/float) with optional slider."""
        var = tk.StringVar()
        
        # Check if this field should use a slider
        if field_def.get("ui") == "slider":
            self._create_slider_field(parent, field_name, field_def, row, var)
        else:
            # Regular text entry
            entry = ttk.Entry(parent, textvariable=var)
            entry.grid(row=row, column=1, padx=8, pady=4, sticky="ew")
            parent.columnconfigure(1, weight=1)
        
        # Set default value
        default_val = field_def.get("default", "")
        if default_val is not None:
            var.set(str(default_val))
        
        # Store variable
        tab_name = self._get_tab_name(parent)
        self.tab_vars[tab_name][field_name] = var
    
    def _create_slider_field(self, parent: ttk.Widget, field_name: str, field_def: Dict[str, Any], row: int, var: tk.StringVar) -> None:
        """Create slider field for numeric input."""
        # Get min/max values
        min_val = field_def.get("min", 0)
        max_val = field_def.get("max", 100)
        default_val = field_def.get("default", min_val)
        
        # Determine resolution based on field type
        ftype = field_def.get("type", "int")
        resolution = 0.1 if ftype.lower() == "float" else 1
        
        # Create slider
        slider = tk.Scale(
            parent,
            from_=min_val,
            to=max_val,
            orient=tk.HORIZONTAL,
            resolution=resolution,
            variable=var,
            showvalue=0
        )
        slider.grid(row=row, column=1, padx=8, pady=4, sticky="ew")
        parent.columnconfigure(1, weight=1)
        
        # Create text entry
        entry = ttk.Entry(parent, textvariable=var, width=8)
        entry.grid(row=row, column=2, padx=(8, 0), pady=4, sticky="w")
        
        # Set default value
        var.set(str(default_val))
        slider.set(default_val)
        
        # Bind text entry changes to update slider
        def on_text_change(*args):
            try:
                if ftype.lower() == "float":
                    val = float(var.get())
                    if min_val <= val <= max_val:
                        slider.set(val)
                else:
                    val = int(var.get())
                    if min_val <= val <= max_val:
                        slider.set(val)
            except ValueError:
                pass
        
        var.trace('w', on_text_change)
    
    def _create_boolean_field(self, parent: ttk.Widget, field_name: str, field_def: Dict[str, Any], row: int) -> None:
        """Create boolean field (checkbox)."""
        var = tk.BooleanVar()
        cb = ttk.Checkbutton(parent, variable=var)
        cb.grid(row=row, column=1, padx=8, pady=4, sticky="w")
        
        # Set default value
        default_val = field_def.get("default", False)
        var.set(default_val)
        
        # Store variable
        tab_name = self._get_tab_name(parent)
        self.tab_vars[tab_name][field_name] = var
    
    def _create_choice_field(self, parent: ttk.Widget, field_name: str, field_def: Dict[str, Any], row: int) -> None:
        """Create choice field (dropdown or radio buttons)."""
        var = tk.StringVar()
        choices = field_def.get("choices", [])
        ui_type = field_def.get("ui", "select")
        default_value = field_def.get("default", None)
        
        # Build choice mapping and values list
        values = []
        choice_mapping = {}
        default_label = None
        
        for choice in choices:
            if isinstance(choice, dict):
                label = str(choice.get("label", choice.get("value", "")))
                value = choice.get("value")
                values.append(label)
                choice_mapping[label] = value
                # Find the label for the default value
                if default_value is not None and value == default_value:
                    default_label = label
            else:
                values.append(str(choice))
                choice_mapping[str(choice)] = choice
                # For simple choices, the value is the same as the label
                if default_value is not None and str(choice) == str(default_value):
                    default_label = str(choice)
        
        if ui_type == "radio":
            # Create radio buttons
            radio_frame = ttk.Frame(parent)
            radio_frame.grid(row=row, column=1, padx=8, pady=4, sticky="w")
            for i, choice in enumerate(values):
                radio = ttk.Radiobutton(
                    radio_frame, 
                    text=choice, 
                    variable=var, 
                    value=choice
                )
                radio.pack(side=tk.LEFT, padx=(0, 16))
        else:
            # Default to combobox (select)
            combo = ttk.Combobox(parent, textvariable=var, values=values, state="readonly")
            combo.grid(row=row, column=1, padx=8, pady=4, sticky="ew")
            parent.columnconfigure(1, weight=1)
        
        # Set default value
        if default_label is not None:
            var.set(default_label)
        
        # Store the choice mapping for later use
        tab_name = self._get_tab_name(parent)
        if not hasattr(self.tab_vars[tab_name], '_choice_mappings'):
            self.tab_vars[tab_name]['_choice_mappings'] = {}
        self.tab_vars[tab_name]['_choice_mappings'][field_name] = choice_mapping
        self.tab_vars[tab_name][field_name] = var
    
    def _create_text_field(self, parent: ttk.Widget, field_name: str, field_def: Dict[str, Any], row: int) -> None:
        """Create text field."""
        var = tk.StringVar()
        entry = ttk.Entry(parent, textvariable=var)
        entry.grid(row=row, column=1, padx=8, pady=4, sticky="ew")
        parent.columnconfigure(1, weight=1)
        
        # Set default value
        default_val = field_def.get("default", "")
        if default_val is not None:
            var.set(str(default_val))
        
        # Store variable
        tab_name = self._get_tab_name(parent)
        self.tab_vars[tab_name][field_name] = var
    
    def _get_tab_name(self, parent: ttk.Widget) -> str:
        """Get tab name from parent widget."""
        # Find the tab name by looking through notebook tabs
        for tab_id in self.notebook.tabs():
            tab_widget = self.notebook.nametowidget(tab_id)
            if tab_widget == parent:
                return self.notebook.tab(tab_id, "text")
        return "Unknown"
    
    def get_tab_vars(self) -> Dict[str, Dict[str, tk.Variable]]:
        """Get all tab variables."""
        return self.tab_vars
