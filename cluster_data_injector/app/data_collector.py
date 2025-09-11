from __future__ import annotations

from typing import Any, Dict

import tkinter as tk


def get_type_default(ftype_l: str) -> Any:
    """Get default value for a field type when no default is specified."""
    if ftype_l == "int":
        return 0
    elif ftype_l == "float":
        return 0.0
    elif ftype_l == "bool":
        return False
    elif ftype_l == "char":
        return ""
    elif ftype_l.startswith("choice:int"):
        return 0
    elif ftype_l.startswith("choice:string"):
        return ""
    else:
        return ""


def collect_values(tab_vars: Dict[str, Dict[str, tk.Variable]], parameters: Dict[str, Dict[str, Any]], flatten: bool = True) -> Dict[str, Any]:
    output: Dict[str, Any] = {}
    for tab_name, fields in parameters.items():
        tab_out: Dict[str, Any] = {}
        for field_name, field_def in fields.items():
            var = tab_vars.get(tab_name, {}).get(field_name)
            if var is None:
                # Use default value from field definition if available
                default_val = field_def.get("default") if isinstance(field_def, dict) else None
                if default_val is not None:
                    tab_out[field_name] = default_val
                continue
            
            value: Any = var.get()
            ftype = field_def["type"] if isinstance(field_def, dict) and "type" in field_def else str(field_def)
            ftype_l = ftype.lower()
            
            # Get default value from field definition
            default_val = field_def.get("default") if isinstance(field_def, dict) else None
            
            try:
                if ftype_l == "int":
                    if value == "" or value is None:
                        value = default_val if default_val is not None else 0
                    else:
                        value = int(value)
                elif ftype_l == "float":
                    if value == "" or value is None:
                        value = default_val if default_val is not None else 0.0
                    else:
                        value = float(value)
                elif ftype_l == "bool":
                    if value == "" or value is None:
                        value = default_val if default_val is not None else False
                    else:
                        value = bool(value)
                elif ftype_l == "char":
                    if value == "" or value is None:
                        value = default_val if default_val is not None else ""
                    else:
                        value = str(value)[:1]
                elif ftype_l.startswith("choice:int"):
                    # Handle choice:int fields - convert label to value
                    choice_mappings = tab_vars.get(tab_name, {}).get('_choice_mappings', {})
                    if field_name in choice_mappings:
                        value = choice_mappings[field_name].get(str(value), value)
                    # Ensure it's an integer
                    try:
                        value = int(value) if value != "" and value is not None else (default_val if default_val is not None else 0)
                    except (ValueError, TypeError):
                        value = default_val if default_val is not None else 0
                elif ftype_l.startswith("choice:string"):
                    # Handle choice:string fields - keep as string
                    choice_mappings = tab_vars.get(tab_name, {}).get('_choice_mappings', {})
                    if field_name in choice_mappings:
                        value = choice_mappings[field_name].get(str(value), value)
                    if value == "" or value is None:
                        value = default_val if default_val is not None else ""
                else:
                    if value == "" or value is None:
                        value = default_val if default_val is not None else ""
                    else:
                        value = str(value)
            except Exception:
                # Use default value on any error
                value = default_val if default_val is not None else get_type_default(ftype_l)
            
            tab_out[field_name] = value

        if flatten:
            output.update(tab_out)
        else:
            output[tab_name] = tab_out
    return output


