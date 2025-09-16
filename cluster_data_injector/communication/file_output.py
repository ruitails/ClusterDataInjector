"""
File output for ClusterDataInjector.

This module handles writing data to files including:
- JSON file output with formatting
- Incremental file naming
- Directory creation
- Atomic writes
"""

import json
import tempfile
from pathlib import Path
from typing import Optional


class FileOutput:
    """File output handler with incremental naming and atomic writes."""
    
    def __init__(
        self,
        output_path: Path,
        indent: int = 2,
        ensure_dir: bool = True,
        incremental: bool = True
    ) -> None:
        """Initialize file output handler."""
        self.output_path = output_path
        self.indent = indent
        self.ensure_dir = ensure_dir
        self.incremental = incremental
        self._counter = 0
    
    def publish(self, payload: str) -> None:
        """Write payload to file."""
        # Determine output file path
        if self.incremental:
            file_path = self._get_incremental_path()
        else:
            file_path = self.output_path
        
        # Ensure directory exists
        if self.ensure_dir:
            file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Write atomically using temporary file
        self._atomic_write(file_path, payload)
    
    def _get_incremental_path(self) -> Path:
        """Get next incremental file path."""
        base_name = self.output_path.stem
        extension = self.output_path.suffix
        parent = self.output_path.parent
        
        while True:
            self._counter += 1
            new_name = f"{base_name}{self._counter}{extension}"
            new_path = parent / new_name
            
            if not new_path.exists():
                return new_path
    
    def _atomic_write(self, file_path: Path, content: str) -> None:
        """Write content to file atomically."""
        # Write to temporary file first
        with tempfile.NamedTemporaryFile(
            mode='w',
            dir=file_path.parent,
            prefix=file_path.stem + '_',
            suffix=file_path.suffix,
            delete=False
        ) as temp_file:
            temp_file.write(content)
            temp_path = Path(temp_file.name)
        
        # Atomic move
        temp_path.replace(file_path)
