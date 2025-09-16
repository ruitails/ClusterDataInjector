"""
Configuration management for ClusterDataInjector.

This module handles loading and managing all configuration files including:
- Main application configuration
- MQTT broker settings
- Parameter definitions
- Environment variable overrides
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional

from ..schema.loader import load_config, load_parameters


class ConfigManager:
    """Manages all application configuration."""
    
    def __init__(
        self,
        config_path: Path,
        mqtt_config_path: Path,
        parameters_path: Path
    ) -> None:
        """Initialize configuration manager with file paths."""
        self.config_path = config_path
        self.mqtt_config_path = mqtt_config_path
        self.parameters_path = parameters_path
        
        # Load configurations
        self._config = self._load_main_config()
        self._mqtt_config = self._load_mqtt_config()
        self._parameters = self._load_parameters()
        
        # Apply environment variable overrides
        self._apply_env_overrides()
    
    def _load_main_config(self) -> Dict[str, Any]:
        """Load main application configuration."""
        try:
            return load_config(self.config_path)
        except Exception as e:
            raise RuntimeError(f"Failed to load main config from {self.config_path}: {e}")
    
    def _load_mqtt_config(self) -> Dict[str, Any]:
        """Load MQTT configuration with fallback defaults."""
        try:
            return load_config(self.mqtt_config_path)
        except FileNotFoundError:
            # Return default MQTT config if file doesn't exist
            return {
                "broker": "test.mosquitto.org",
                "port": 1883,
                "topic": "vehicle/parameters",
                "qos": 1,
                "retain": False,
                "client_id": "cluster_data_injector",
                "keepalive": 60,
                "username": None,
                "password": None,
                "transport": "tcp",
                "tls": {"enabled": False}
            }
        except Exception as e:
            raise RuntimeError(f"Failed to load MQTT config from {self.mqtt_config_path}: {e}")
    
    def _load_parameters(self) -> Dict[str, Dict[str, Any]]:
        """Load parameter definitions."""
        try:
            return load_parameters(self.parameters_path)
        except Exception as e:
            raise RuntimeError(f"Failed to load parameters from {self.parameters_path}: {e}")
    
    def _apply_env_overrides(self) -> None:
        """Apply environment variable overrides to MQTT config."""
        # Apply environment variable overrides (no credentials for security)
        self._mqtt_config["broker"] = os.getenv("MQTT_BROKER", self._mqtt_config.get("broker"))
        self._mqtt_config["port"] = int(os.getenv("MQTT_PORT", self._mqtt_config.get("port", 1883)))
        self._mqtt_config["topic"] = os.getenv("MQTT_TOPIC", self._mqtt_config.get("topic"))
    
    @property
    def config(self) -> Dict[str, Any]:
        """Get main application configuration."""
        return self._config.copy()
    
    @property
    def mqtt_config(self) -> Dict[str, Any]:
        """Get MQTT configuration."""
        return self._mqtt_config.copy()
    
    @property
    def parameters(self) -> Dict[str, Dict[str, Any]]:
        """Get parameter definitions."""
        return self._parameters.copy()
    
    def get_logging_level(self) -> str:
        """Get logging level from configuration."""
        return self._config.get("logging", {}).get("level", "INFO")
    
    def get_output_mode(self) -> str:
        """Get output mode from configuration."""
        return self._config.get("mode", "file")
    
    def get_flatten_output(self) -> bool:
        """Get flatten output setting from configuration."""
        return bool(self._config.get("flatten_output", True))
    
    def get_file_config(self) -> Dict[str, Any]:
        """Get file output configuration."""
        return self._config.get("file", {})
    
    def save_mqtt_config(self, mqtt_settings: Dict[str, Any]) -> None:
        """Save MQTT configuration to file (excluding credentials for security)."""
        try:
            # Update MQTT settings (excluding credentials for security)
            self._mqtt_config.update({
                "broker": mqtt_settings.get("broker", self._mqtt_config["broker"]),
                "port": mqtt_settings.get("port", self._mqtt_config["port"]),
                "topic": mqtt_settings.get("topic", self._mqtt_config["topic"]),
                "qos": mqtt_settings.get("qos", self._mqtt_config["qos"]),
                # Username and password are not saved for security reasons
            })
            
            # Save to file
            with open(self.mqtt_config_path, 'w') as f:
                json.dump(self._mqtt_config, f, indent=2)
                
        except Exception as e:
            raise RuntimeError(f"Failed to save MQTT config: {e}")
