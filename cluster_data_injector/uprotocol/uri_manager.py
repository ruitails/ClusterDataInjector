"""
URI management for uProtocol integration.

This module handles UUri creation and management for vehicle parameters
following the uProtocol specification.
"""

from typing import Dict, Optional
from dataclasses import dataclass


@dataclass
class VehicleURIs:
    """Predefined URIs for vehicle parameters following uProtocol spec."""
    
    # Authority for vehicle data
    AUTHORITY = "vehicle.clusterdata"
    
    # Resource paths for different parameter categories
    MAIN_PARAMETERS = "main"
    ENGINE_PARAMETERS = "engine"
    BATTERY_PARAMETERS = "battery"
    ENVIRONMENT_PARAMETERS = "environment"
    MOCK_DATA = "mock"
    
    # Operations
    PUBLISH = "publish"
    REQUEST = "request"
    RESPONSE = "response"


class UUriManager:
    """Manages UUri creation and validation for vehicle parameters."""
    
    def __init__(self, authority: str = VehicleURIs.AUTHORITY):
        """Initialize URI manager with authority."""
        self.authority = authority
    
    def create_vehicle_uri(self, resource: str, operation: str = VehicleURIs.PUBLISH) -> str:
        """Create a UUri for vehicle parameters.
        
        Args:
            resource: Resource path (e.g., 'main', 'engine', 'battery')
            operation: Operation type (e.g., 'publish', 'request', 'response')
            
        Returns:
            UUri string in format: uuri://authority/resource/operation
        """
        return f"uuri://{self.authority}/{resource}/{operation}"
    
    def create_main_parameters_uri(self) -> str:
        """Create URI for main vehicle parameters."""
        return self.create_vehicle_uri(VehicleURIs.MAIN_PARAMETERS)
    
    def create_engine_parameters_uri(self) -> str:
        """Create URI for engine parameters."""
        return self.create_vehicle_uri(VehicleURIs.ENGINE_PARAMETERS)
    
    def create_battery_parameters_uri(self) -> str:
        """Create URI for battery parameters."""
        return self.create_vehicle_uri(VehicleURIs.BATTERY_PARAMETERS)
    
    def create_environment_parameters_uri(self) -> str:
        """Create URI for environment parameters."""
        return self.create_vehicle_uri(VehicleURIs.ENVIRONMENT_PARAMETERS)
    
    def create_mock_data_uri(self) -> str:
        """Create URI for mock data."""
        return self.create_vehicle_uri(VehicleURIs.MOCK_DATA)
    
    def get_uri_for_parameters(self, parameters: Dict[str, any]) -> str:
        """Determine appropriate URI based on parameter content.
        
        Args:
            parameters: Dictionary of vehicle parameters
            
        Returns:
            Appropriate UUri for the parameter set
        """
        # Categorize parameters based on content
        if any(key in parameters for key in ['TypeOfVehicle', 'Gear', 'SpeedUnit', 'Economy']):
            return self.create_main_parameters_uri()
        elif any(key in parameters for key in ['Speed', 'RPM', 'EngineTemperature', 'OilPressure']):
            return self.create_engine_parameters_uri()
        elif any(key in parameters for key in ['Battery', 'Range', 'FuelLevel']):
            return self.create_battery_parameters_uri()
        elif any(key in parameters for key in ['AmbientTemperature', 'TemperatureUnit', 'TirePressure']):
            return self.create_environment_parameters_uri()
        else:
            # Default to main parameters for unknown parameter sets
            return self.create_main_parameters_uri()
    
    def parse_uri(self, uri: str) -> Dict[str, str]:
        """Parse a UUri into its components.
        
        Args:
            uri: UUri string to parse
            
        Returns:
            Dictionary with 'authority', 'resource', 'operation' keys
        """
        if not uri.startswith("uuri://"):
            raise ValueError(f"Invalid UUri format: {uri}")
        
        # Remove uuri:// prefix
        uri_part = uri[7:]
        parts = uri_part.split("/")
        
        if len(parts) < 2:
            raise ValueError(f"Invalid UUri format: {uri}")
        
        return {
            "authority": parts[0],
            "resource": parts[1],
            "operation": parts[2] if len(parts) > 2 else VehicleURIs.PUBLISH
        }
