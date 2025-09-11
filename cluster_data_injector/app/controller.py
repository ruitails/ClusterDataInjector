from __future__ import annotations

import json
import threading
from typing import Any, Dict, Optional

from .data_collector import collect_values
from ..outputs.base import OutputTransport


class Controller:
    def __init__(
        self,
        tab_vars: Dict[str, Dict[str, Any]],
        parameters: Dict[str, Dict[str, Any]],
        *,
        flatten_output: bool,
        file_output: Optional[OutputTransport] = None,
        mqtt_output: Optional[OutputTransport] = None,
        on_status: Optional[callable] = None,
        indent: int = 2,
    ) -> None:
        self._tab_vars = tab_vars
        self._parameters = parameters
        self._flatten_output = flatten_output
        self._file_output = file_output
        self._mqtt_output = mqtt_output
        self._on_status = on_status
        self._indent = indent

    def _notify(self, message: str) -> None:
        if self._on_status:
            try:
                self._on_status(message)
            except Exception:
                pass

    def send(self, mode: str) -> None:
        def worker() -> None:
            try:
                payload_obj = collect_values(self._tab_vars, self._parameters, flatten=self._flatten_output)
                
                # Format JSON with proper indentation for file output
                if mode in {"file", "both"} and self._file_output is not None:
                    file_payload = json.dumps(payload_obj, ensure_ascii=False, sort_keys=True, indent=self._indent)
                    self._file_output.publish(file_payload)
                
                # Use compact JSON for MQTT output
                if mode in {"mqtt", "both"} and self._mqtt_output is not None:
                    mqtt_payload = json.dumps(payload_obj, ensure_ascii=False, sort_keys=True)
                    try:
                        self._mqtt_output.publish(mqtt_payload)
                    except Exception as mqtt_exc:
                        self._notify(f"MQTT publish failed: {mqtt_exc}")
                        return
                
                self._notify("Send successful")
            except Exception as exc:
                self._notify(f"Send failed: {exc}")

        threading.Thread(target=worker, daemon=True).start()


