from __future__ import annotations

import json
import os
from pathlib import Path


class FileOutput:
    def __init__(self, path: Path, indent: int = 2, ensure_dir: bool = True, incremental: bool = False) -> None:
        self._path = Path(path)
        self._indent = indent
        self._ensure_dir = ensure_dir
        self._incremental = incremental
        self._counter = 0

    def _get_next_filename(self) -> Path:
        """Get the next incremental filename"""
        if not self._incremental:
            return self._path
        
        # Extract directory and base name
        directory = self._path.parent
        base_name = self._path.stem  # filename without extension
        extension = self._path.suffix  # .json
        
        # Find the next available number
        counter = 1
        while True:
            filename = f"{base_name}{counter}{extension}"
            file_path = directory / filename
            if not file_path.exists():
                return file_path
            counter += 1

    def publish(self, payload: str) -> None:
        if self._ensure_dir:
            self._path.parent.mkdir(parents=True, exist_ok=True)
        
        # Get the appropriate filename
        output_path = self._get_next_filename()
        
        # Write with atomic operation
        tmp_path = output_path.with_suffix(output_path.suffix + ".tmp")
        tmp_path.write_text(payload, encoding="utf-8")
        tmp_path.replace(output_path)
