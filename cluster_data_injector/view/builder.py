from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Any, Dict, Tuple


def build_ui(root: tk.Tk, parameters: Dict[str, Dict[str, Any]]) -> Tuple[ttk.Notebook, Dict[str, Dict[str, tk.Variable]]]:
    # Create main container
    main_frame = ttk.Frame(root)
    main_frame.pack(fill=tk.BOTH, expand=True)
    
    # Create notebook for parameter tabs
    notebook = ttk.Notebook(main_frame)
    notebook.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

    tab_vars: Dict[str, Dict[str, tk.Variable]] = {}

    for tab_name, fields in parameters.items():
        frame = ttk.Frame(notebook)
        notebook.add(frame, text=tab_name)

        row = 0
        tab_vars[tab_name] = {}
        for field_name, field_def in fields.items():
            label = ttk.Label(frame, text=field_name)
            label.grid(row=row, column=0, padx=8, pady=4, sticky="w")

            ftype = field_def["type"] if isinstance(field_def, dict) and "type" in field_def else str(field_def).lower()

            if ftype.lower() in {"int", "float", "string", "char"}:
                var = tk.StringVar()
                
                # Check if this field should use a slider
                if isinstance(field_def, dict) and field_def.get("ui") == "slider":
                    # Get min/max values
                    min_val = field_def.get("min", 0)
                    max_val = field_def.get("max", 100)
                    default_val = field_def.get("default", min_val)
                    
                    # Determine resolution based on field type
                    ftype = field_def["type"] if isinstance(field_def, dict) and "type" in field_def else str(field_def)
                    ftype_l = ftype.lower()
                    resolution = 0.1 if ftype_l == "float" else 1
                    
                    # Create slider
                    slider = tk.Scale(
                        frame,
                        from_=min_val,
                        to=max_val,
                        orient=tk.HORIZONTAL,
                        resolution=resolution,
                        variable=var,
                        showvalue=0
                    )
                    slider.grid(row=row, column=1, padx=8, pady=4, sticky="ew")
                    frame.columnconfigure(1, weight=1)
                    
                    # Create text entry
                    entry = ttk.Entry(frame, textvariable=var, width=8)
                    entry.grid(row=row, column=2, padx=(8, 0), pady=4, sticky="w")
                    
                    # Set default value
                    var.set(str(default_val))
                    slider.set(default_val)
                    
                    # Bind text entry changes to update slider
                    def on_text_change(*args):
                        try:
                            if ftype_l == "float":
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
                    
                else:
                    # Regular text entry
                    entry = ttk.Entry(frame, textvariable=var)
                    entry.grid(row=row, column=1, padx=8, pady=4, sticky="ew")
                    frame.columnconfigure(1, weight=1)
                
                tab_vars[tab_name][field_name] = var
            elif ftype.lower() == "bool":
                var = tk.BooleanVar()
                cb = ttk.Checkbutton(frame, variable=var)
                cb.grid(row=row, column=1, padx=8, pady=4, sticky="w")
                tab_vars[tab_name][field_name] = var
            elif ftype.lower().startswith("choice"):
                var = tk.StringVar()
                values = []
                choice_mapping = {}  # Store label -> value mapping
                
                if isinstance(field_def, dict):
                    choices = field_def.get("choices", [])
                    ui_type = field_def.get("ui", "select")
                    default_value = field_def.get("default", None)
                    default_label = None
                    
                    for c in choices:
                        if isinstance(c, dict):
                            label = str(c.get("label", c.get("value", "")))
                            value = c.get("value")
                            values.append(label)
                            choice_mapping[label] = value
                            # Find the label for the default value
                            if default_value is not None and value == default_value:
                                default_label = label
                        else:
                            values.append(str(c))
                            choice_mapping[str(c)] = c
                            # For simple choices, the value is the same as the label
                            if default_value is not None and str(c) == str(default_value):
                                default_label = str(c)
                    
                    if ui_type == "radio":
                        # Create radio buttons
                        radio_frame = ttk.Frame(frame)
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
                        combo = ttk.Combobox(frame, textvariable=var, values=values, state="readonly")
                        combo.grid(row=row, column=1, padx=8, pady=4, sticky="ew")
                        
                    # Set default value
                    if default_label is not None:
                        var.set(default_label)
                
                # Store the choice mapping for later use
                if not hasattr(tab_vars[tab_name], '_choice_mappings'):
                    tab_vars[tab_name]['_choice_mappings'] = {}
                tab_vars[tab_name]['_choice_mappings'][field_name] = choice_mapping
                tab_vars[tab_name][field_name] = var
            else:
                var = tk.StringVar()
                entry = ttk.Entry(frame, textvariable=var)
                entry.grid(row=row, column=1, padx=8, pady=4, sticky="ew")
                frame.columnconfigure(1, weight=1)
                tab_vars[tab_name][field_name] = var

            row += 1

    return notebook, tab_vars


