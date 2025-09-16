"""
Main application controller for ClusterDataInjector.

This module orchestrates the application logic including:
- Data collection and processing
- Output transport management
- Status notifications
- Mock data generation
"""

import json
import random
import threading
import time
from typing import Any, Dict, Optional, Callable

from .config_manager import ConfigManager
from .data_collector import DataCollector
from ..communication import TransportManager


class AppController:
    """Main application controller."""
    
    def __init__(self, config_manager: ConfigManager) -> None:
        """Initialize application controller."""
        self.config_manager = config_manager
        self.data_collector = DataCollector(config_manager.parameters)
        self.transport_manager = TransportManager(config_manager)
        
        # Status callback
        self._on_status: Optional[Callable[[str], None]] = None
        
        # Mock data state
        self._mock_data_running = False
        self._mock_data_thread: Optional[threading.Thread] = None
    
    def set_status_callback(self, callback: Callable[[str], None]) -> None:
        """Set status notification callback."""
        self._on_status = callback
        self.transport_manager.set_status_callback(callback)
    
    def _notify(self, message: str) -> None:
        """Send status notification."""
        if self._on_status:
            try:
                self._on_status(message)
            except Exception:
                pass
    
    def send_data(self, mode: str, tab_vars: Dict[str, Dict[str, Any]]) -> None:
        """Send collected data via specified mode."""
        def worker() -> None:
            try:
                # Collect data from UI variables
                payload_obj = self.data_collector.collect_values(
                    tab_vars, 
                    flatten=self.config_manager.get_flatten_output()
                )
                
                # Send via transport manager
                self.transport_manager.send_data(payload_obj, mode)
                self._notify("Send successful")
                
            except Exception as exc:
                self._notify(f"Send failed: {exc}")
        
        threading.Thread(target=worker, daemon=True).start()
    
    def generate_mock_data(self) -> Dict[str, Any]:
        """Generate random vehicle data for testing."""
        # Generate random values based on parameter definitions
        mock_data = {
            "TypeOfVehicle": random.choice([0, 1]),  # Petrol or Electric
            "Gear": random.choice(["P", "R", "N", "D"]),  # Gear selection
            "Speed": random.randint(0, 260),
            "SpeedUnit": random.choice(["km/h", "mph"]),  # Speed unit
            "RPM": round(random.uniform(0.0, 6.0), 1),
            "Economy": random.choice(["Eco", "Normal", "Sport"]),  # Economy mode
            "AmbientTemperature": random.randint(-20, 50),
            "EngineTemperature": random.randint(70, 120),
            "Battery": random.randint(0, 100),
            "Range": random.randint(50, 500),
            "FuelLevel": random.randint(0, 100),
            "OilPressure": random.randint(1, 5),
            "BrakeFluid": random.randint(0, 100),
            "CoolantLevel": random.randint(0, 100),
            "TirePressure": round(random.uniform(25.0, 35.0), 1),
            "CruiseControl": random.choice([True, False]),
            "ShareLocation": random.choice([True, False]),
            "TemperatureUnit": random.choice([0, 1]),  # Celsius or Fahrenheit
            "Timestamp": int(time.time())
        }
        return mock_data
    
    def _mock_data_loop(self) -> None:
        """Continuously send mock data to MQTT broker."""
        while self._mock_data_running:
            try:
                # Generate mock data
                mock_data = self.generate_mock_data()
                
                # Send via MQTT if connected
                if self.transport_manager.is_mqtt_connected():
                    json_data = json.dumps(mock_data, indent=2)
                    self.transport_manager.send_mqtt_data(json_data)
                    
                    # Create a comprehensive status message
                    status_parts = []
                    status_parts.append(f"Gear={mock_data['Gear']}")
                    status_parts.append(f"Speed={mock_data['Speed']}{mock_data['SpeedUnit']}")
                    status_parts.append(f"RPM={mock_data['RPM']}")
                    status_parts.append(f"Temp={mock_data['AmbientTemperature']}°C")
                    status_parts.append(f"Battery={mock_data['Battery']}%")
                    status_parts.append(f"Range={mock_data['Range']}km")
                    
                    self._notify(f"📡 Mock data sent: {', '.join(status_parts)}")
                
                # Wait 2 seconds before next send
                time.sleep(2)
                
            except Exception as e:
                self._notify(f"✗ Mock data error: {e}")
                break
    
    def start_mock_data(self) -> None:
        """Start sending mock data."""
        if not self.transport_manager.is_mqtt_connected():
            self._notify("✗ Cannot start mock data: MQTT not connected")
            return
        
        if self._mock_data_running:
            self._notify("ℹ Mock data already running")
            return
        
        self._mock_data_running = True
        self._mock_data_thread = threading.Thread(target=self._mock_data_loop, daemon=True)
        self._mock_data_thread.start()
        
        self._notify("✓ Mock data started - sending every 2 seconds")
    
    def stop_mock_data(self) -> None:
        """Stop sending mock data."""
        self._mock_data_running = False
        self._notify("✓ Mock data stopped")
    
    def is_mock_data_running(self) -> bool:
        """Check if mock data is currently running."""
        return self._mock_data_running
    
    def connect_mqtt(self, broker_settings: Dict[str, Any], credentials: Optional[Dict[str, str]] = None) -> None:
        """Connect to MQTT broker with given settings."""
        self.transport_manager.connect_mqtt(broker_settings, credentials)
    
    def disconnect_mqtt(self) -> None:
        """Disconnect from MQTT broker."""
        self.transport_manager.disconnect_mqtt()
        # Stop mock data when disconnecting
        if self._mock_data_running:
            self.stop_mock_data()
    
    def is_mqtt_connected(self) -> bool:
        """Check if MQTT is connected."""
        return self.transport_manager.is_mqtt_connected()
    
    def get_mqtt_status(self) -> str:
        """Get MQTT connection status."""
        return self.transport_manager.get_mqtt_status()
