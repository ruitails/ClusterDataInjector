from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Mapping, MutableMapping


def load_parameters(path: Path) -> Dict[str, Dict[str, Any]]:
    """Load parameters.json and return as a nested dict.

    The function is schema-agnostic (rich or minimal), normalization occurs later.
    """
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, Mapping):
        raise ValueError("parameters.json must be a JSON object of tabs → fields")
    # Shallow validate structure
    for tab_name, fields in data.items():
        if not isinstance(fields, Mapping):
            raise ValueError(f"Tab '{tab_name}' must map to an object of fields")
    return dict(data)


def load_config(path: Path) -> Dict[str, Any]:
    cfg = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(cfg, Mapping):
        raise ValueError("config.json must be a JSON object")
    return dict(cfg)
