"""
Data collection and processing for ClusterDataInjector.

This module handles collecting data from UI variables and processing it
for output to various transport layers.
"""

from typing import Any, Dict


class DataCollector:
    """Handles data collection from UI variables."""
    
    def __init__(self, parameters: Dict[str, Dict[str, Any]]) -> None:
        """Initialize data collector with parameter definitions."""
        self.parameters = parameters
    
    def collect_values(self, tab_vars: Dict[str, Dict[str, Any]], flatten: bool = True) -> Dict[str, Any]:
        """Collect values from UI variables and return as structured data."""
        result = {}
        
        for tab_name, fields in self.parameters.items():
            tab_data = {}
            
            for field_name, field_def in fields.items():
                if field_name in tab_vars.get(tab_name, {}):
                    var = tab_vars[tab_name][field_name]
                    value = self._get_var_value(var, field_def)
                    tab_data[field_name] = value
            
            if flatten:
                # Flatten the structure - merge tab data into main result
                result.update(tab_data)
            else:
                # Keep nested structure
                result[tab_name] = tab_data
        
        return result
    
    def _get_var_value(self, var, field_def: Dict[str, Any]) -> Any:
        """Extract value from UI variable based on field definition."""
        try:
            # Get the raw value from the variable
            raw_value = var.get()
            
            # Handle choice fields that use label->value mapping
            if isinstance(field_def, dict) and field_def.get("type", "").startswith("choice"):
                choice_mappings = getattr(var, '_choice_mappings', {})
                if field_name in choice_mappings:
                    # Convert label back to actual value
                    choice_mapping = choice_mappings[field_name]
                    return choice_mapping.get(raw_value, raw_value)
            
            # Convert to appropriate type based on field definition
            field_type = field_def.get("type", "string") if isinstance(field_def, dict) else "string"
            
            if field_type == "int":
                return int(raw_value) if raw_value else 0
            elif field_type == "float":
                return float(raw_value) if raw_value else 0.0
            elif field_type == "bool":
                return bool(raw_value)
            elif field_type.startswith("choice:int"):
                return int(raw_value) if raw_value else 0
            elif field_type.startswith("choice:string"):
                return str(raw_value) if raw_value else ""
            else:
                return str(raw_value) if raw_value else ""
                
        except (ValueError, TypeError):
            # Return default value if conversion fails
            if isinstance(field_def, dict) and "default" in field_def:
                return field_def["default"]
            return "" if field_type != "bool" else False
