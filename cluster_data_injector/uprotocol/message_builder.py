"""
uProtocol message builder for vehicle parameters.

This module handles creation of UMessage objects following the uProtocol
specification for vehicle data transmission.
"""

import json
import time
import uuid
from typing import Any, Dict, Optional
from dataclasses import dataclass

from uprotocol.v1.umessage_pb2 import UMessage
from uprotocol.v1.uattributes_pb2 import UAttributes, UMessageType, UPriority
from uprotocol.v1.uri_pb2 import UUri
from uprotocol.v1.ucode_pb2 import UCode
from uprotocol.communication.upayload import UPayload
from uprotocol.uri.serializer.uriserializer import UriSerializer
from uprotocol.transport.builder.umessagebuilder import UMessageBuilder
from uprotocol.uuid.factory.uuidfactory import Factories


@dataclass
class MessageMetadata:
    """Metadata for uProtocol messages."""
    source: str = "uuri://vehicle.clusterdata/injector"
    priority: int = 4  # UPriority.UPRIORITY_CS4
    ttl: int = 300  # 5 minutes
    content_type: str = "application/json"
    encoding: str = "utf-8"


class UProtocolMessageBuilder:
    """Builds uProtocol UMessage objects for vehicle parameters."""
    
    def __init__(self, metadata: Optional[MessageMetadata] = None):
        """Initialize message builder."""
        self.metadata = metadata or MessageMetadata()
    
    def create_vehicle_data_message(
        self,
        parameters: Dict[str, Any],
        destination_uri: str,
        message_type: str = "publish"
    ) -> UMessage:
        """Create a UMessage for vehicle parameters using real up-python.
        
        Args:
            parameters: Dictionary of vehicle parameters
            destination_uri: Destination UUri for the message
            message_type: Type of message (publish, request, response)
            
        Returns:
            UMessage object ready for transmission
        """
        # Create payload using real up-python
        payload = self._create_payload(parameters)
        
        # Create source and destination URIs using real up-python
        source_uri = self._create_uri(self.metadata.source)
        dest_uri = self._create_uri(destination_uri)
        
        # Create UMessage using real up-python UMessageBuilder
        if message_type == "publish":
            builder = UMessageBuilder.publish(source_uri)
            message = builder.with_sink(dest_uri).with_priority(self.metadata.priority).with_ttl(self.metadata.ttl).build_from_upayload(payload)
        elif message_type == "request":
            builder = UMessageBuilder.request(source_uri, dest_uri, self.metadata.ttl)
            message = builder.with_priority(self.metadata.priority).build_from_upayload(payload)
        elif message_type == "response":
            # For response, we need a request ID - using a default UUID for now
            req_id = Factories.UPROTOCOL.create()
            builder = UMessageBuilder.response(source_uri, dest_uri, req_id)
            message = builder.with_priority(self.metadata.priority).build_from_upayload(payload)
        else:
            # Default to publish
            builder = UMessageBuilder.publish(source_uri)
            message = builder.with_sink(dest_uri).with_priority(self.metadata.priority).with_ttl(self.metadata.ttl).build_from_upayload(payload)
        
        return message
    
    def _create_payload(self, parameters: Dict[str, Any]) -> UPayload:
        """Create UPayload from vehicle parameters using real up-python."""
        # Serialize parameters to JSON
        json_data = json.dumps(parameters, ensure_ascii=False, sort_keys=True)
        data_bytes = json_data.encode(self.metadata.encoding)
        
        # Create payload using real up-python UPayload
        payload = UPayload(
            data=data_bytes,
            format=1  # JSON format
        )
        
        return payload
    
    def _create_uri(self, uri_string: str) -> UUri:
        """Create UUri from string using real up-python."""
        # Use real up-python UriSerializer
        serializer = UriSerializer()
        try:
            uri = serializer.deserialize(uri_string)
            return uri
        except Exception as e:
            raise ValueError(f"Invalid UUri format: {uri_string} - {e}")
    
    
    def extract_parameters_from_message(self, message: UMessage) -> Dict[str, Any]:
        """Extract vehicle parameters from a UMessage using real up-python.
        
        Args:
            message: UMessage to extract parameters from
            
        Returns:
            Dictionary of vehicle parameters
        """
        if message.payload.format != 1:  # JSON format
            raise ValueError(f"Unsupported payload format: {message.payload.format}")
        
        # Decode JSON data
        json_data = message.payload.data.decode(self.metadata.encoding)
        return json.loads(json_data)
    
    def get_message_info(self, message: UMessage) -> Dict[str, Any]:
        """Get information about a UMessage using real up-python.
        
        Args:
            message: UMessage to analyze
            
        Returns:
            Dictionary with message information
        """
        # Serialize URIs for display
        serializer = UriSerializer()
        source_uri_str = serializer.serialize(message.attributes.source)
        sink_uri_str = serializer.serialize(message.attributes.sink) if message.attributes.HasField('sink') else "None"
        
        return {
            "id": message.attributes.id,
            "type": message.attributes.type,
            "priority": message.attributes.priority,
            "ttl": message.attributes.ttl,
            "source": source_uri_str,
            "destination": sink_uri_str,
            "payload_size": len(message.payload.data),
            "payload_format": message.payload.format
        }
