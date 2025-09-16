"""
Transport manager for ClusterDataInjector.

This module manages all output transports including:
- MQTT client management
- File output management
- Transport coordination
- Status monitoring
"""

import json
import threading
from pathlib import Path
from typing import Any, Dict, Optional, Callable

from .mqtt_client import MQTTClient, MQTTConfig
from .file_output import FileOutput
from ..core.config_manager import ConfigManager


class TransportManager:
    """Manages all output transports."""
    
    def __init__(self, config_manager: ConfigManager) -> None:
        """Initialize transport manager."""
        self.config_manager = config_manager
        self._on_status: Optional[Callable[[str], None]] = None
        
        # Initialize transports
        self._file_output: Optional[FileOutput] = None
        self._mqtt_client: Optional[MQTTClient] = None
        
        # Initialize file output if configured
        self._setup_file_output()
    
    def set_status_callback(self, callback: Callable[[str], None]) -> None:
        """Set status notification callback."""
        self._on_status = callback
    
    def _notify(self, message: str) -> None:
        """Send status notification."""
        if self._on_status:
            try:
                self._on_status(message)
            except Exception:
                pass
    
    def _setup_file_output(self) -> None:
        """Setup file output if configured."""
        config = self.config_manager.config
        mode = config.get("mode", "file")
        
        if mode in {"file", "both"}:
            file_config = config.get("file", {})
            output_path = Path(file_config.get("path", "out/MockData.json"))
            indent = int(file_config.get("indent", 2))
            ensure_dir = bool(file_config.get("ensure_dir", True))
            incremental = bool(file_config.get("incremental", True))
            
            self._file_output = FileOutput(
                output_path=output_path,
                indent=indent,
                ensure_dir=ensure_dir,
                incremental=incremental
            )
    
    def connect_mqtt(self, broker_settings: Dict[str, Any], credentials: Optional[Dict[str, str]] = None) -> None:
        """Connect to MQTT broker with given settings."""
        def connect_thread():
            try:
                # Create MQTT config
                mqtt_config = MQTTConfig(
                    broker=broker_settings.get("broker", "localhost"),
                    port=int(broker_settings.get("port", 1883)),
                    topic=broker_settings.get("topic", "vehicle/parameters"),
                    qos=int(broker_settings.get("qos", 1)),
                    retain=broker_settings.get("retain", False),
                    client_id=broker_settings.get("client_id", "cluster_data_injector"),
                    keepalive=broker_settings.get("keepalive", 60),
                    username=credentials.get("username") if credentials else None,
                    password=credentials.get("password") if credentials else None,
                    transport=broker_settings.get("transport", "tcp"),
                    tls_enabled=broker_settings.get("tls_enabled", False),
                    tls_ca_certs=broker_settings.get("tls_ca_certs"),
                    tls_certfile=broker_settings.get("tls_certfile"),
                    tls_keyfile=broker_settings.get("tls_keyfile"),
                    tls_insecure=broker_settings.get("tls_insecure", False),
                )
                
                # Create and connect MQTT client
                self._mqtt_client = MQTTClient(mqtt_config, on_status=self._notify)
                self._mqtt_client.connect()
                
            except Exception as e:
                self._notify(f"✗ MQTT connection failed: {e}")
        
        # Connect in separate thread to avoid blocking UI
        threading.Thread(target=connect_thread, daemon=True).start()
    
    def disconnect_mqtt(self) -> None:
        """Disconnect from MQTT broker."""
        if self._mqtt_client:
            try:
                self._mqtt_client.disconnect()
                self._mqtt_client = None
                self._notify("✓ Disconnected from MQTT broker")
            except Exception as e:
                self._notify(f"✗ MQTT disconnect failed: {e}")
    
    def is_mqtt_connected(self) -> bool:
        """Check if MQTT is connected."""
        return self._mqtt_client is not None and self._mqtt_client.is_connected()
    
    def get_mqtt_status(self) -> str:
        """Get MQTT connection status."""
        if self.is_mqtt_connected():
            return "Connected"
        elif self._mqtt_client is not None:
            return "Disconnected"
        else:
            return "Not configured"
    
    def send_data(self, data: Dict[str, Any], mode: str) -> None:
        """Send data via specified mode."""
        if mode in {"file", "both"} and self._file_output is not None:
            # Format JSON with proper indentation for file output
            file_payload = json.dumps(data, ensure_ascii=False, sort_keys=True, indent=self._file_output.indent)
            self._file_output.publish(file_payload)
        
        if mode in {"mqtt", "both"} and self.is_mqtt_connected():
            try:
                # Use uProtocol-enabled publish method if available
                if hasattr(self._mqtt_client, 'publish_vehicle_data'):
                    self._mqtt_client.publish_vehicle_data(data)
                else:
                    # Fallback to standard JSON publish
                    mqtt_payload = json.dumps(data, ensure_ascii=False, sort_keys=True)
                    self._mqtt_client.publish(mqtt_payload)
            except Exception as e:
                self._notify(f"MQTT publish failed: {e}")
    
    def send_mqtt_data(self, payload: str) -> None:
        """Send raw payload via MQTT."""
        if self.is_mqtt_connected():
            try:
                self._mqtt_client.publish(payload)
            except Exception as e:
                self._notify(f"MQTT publish failed: {e}")
        else:
            raise RuntimeError("MQTT not connected")
