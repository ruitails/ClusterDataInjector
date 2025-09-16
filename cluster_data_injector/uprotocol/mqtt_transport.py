"""
uProtocol MQTT transport integration.

This module provides MQTT transport integration with uProtocol,
wrapping MQTT messages in uProtocol UMessage format.
"""

import json
import threading
import time
from typing import Any, Callable, Dict, Optional

import paho.mqtt.client as mqtt
from uprotocol.v1.umessage_pb2 import UMessage

from .message_builder import UProtocolMessageBuilder, MessageMetadata
from .uri_manager import UUriManager


class UProtocolMQTTTransport:
    """MQTT transport with uProtocol integration."""
    
    def __init__(
        self,
        broker: str = "localhost",
        port: int = 1883,
        client_id: str = "cluster_data_injector_uprotocol",
        username: Optional[str] = None,
        password: Optional[str] = None,
        on_status: Optional[Callable[[str], None]] = None
    ):
        """Initialize uProtocol MQTT transport."""
        
        self.broker = broker
        self.port = port
        self.client_id = client_id
        self.username = username
        self.password = password
        self.on_status = on_status
        
        # Initialize components
        self.uri_manager = UUriManager()
        self.message_builder = UProtocolMessageBuilder()
        
        # MQTT client
        self.client = None
        self.connected = False
        self.connection_lock = threading.Lock()
        
        # Message handlers
        self.message_handlers: Dict[str, Callable[[UMessage], None]] = {}
    
    def connect(self) -> None:
        """Connect to MQTT broker."""
        with self.connection_lock:
            if self.connected:
                return
            
            try:
                # Create MQTT client
                self.client = mqtt.Client(client_id=self.client_id)
                
                # Set up callbacks
                self.client.on_connect = self._on_connect
                self.client.on_disconnect = self._on_disconnect
                self.client.on_message = self._on_message
                self.client.on_publish = self._on_publish
                
                # Configure authentication
                if self.username and self.password:
                    self.client.username_pw_set(self.username, self.password)
                    if self.on_status:
                        self.on_status(f"Using MQTT credentials: {self.username}")
                else:
                    if self.on_status:
                        self.on_status("Connecting to MQTT without credentials (anonymous)")
                
                # Connect to broker
                self.client.connect(self.broker, self.port, keepalive=60)
                self.client.loop_start()
                
                # Wait for connection
                start_time = time.time()
                while not self.connected and (time.time() - start_time) < 5.0:
                    time.sleep(0.1)
                
                if not self.connected:
                    raise RuntimeError(f"Failed to connect to MQTT broker {self.broker}:{self.port}")
                    
            except Exception as e:
                self.connected = False
                if self.client:
                    try:
                        self.client.loop_stop()
                        self.client.disconnect()
                    except:
                        pass
                    self.client = None
                raise RuntimeError(f"MQTT connection failed: {e}")
    
    def disconnect(self) -> None:
        """Disconnect from MQTT broker."""
        with self.connection_lock:
            self.connected = False
            
            if self.client:
                try:
                    self.client.loop_stop()
                    self.client.disconnect()
                    time.sleep(0.2)
                except Exception:
                    pass
                finally:
                    self.client = None
    
    def publish_vehicle_data(
        self,
        parameters: Dict[str, Any],
        topic: str = "vehicle/parameters",
        message_type: str = "publish"
    ) -> None:
        """Publish vehicle data using uProtocol.
        
        Args:
            parameters: Dictionary of vehicle parameters
            topic: MQTT topic to publish to
            message_type: Type of message (publish, request, response)
        """
        if not self.connected or not self.client:
            raise RuntimeError("Not connected to MQTT broker")
        
        try:
            # Determine appropriate URI for parameters
            destination_uri = self.uri_manager.get_uri_for_parameters(parameters)
            
            # Create uProtocol message
            umessage = self.message_builder.create_vehicle_data_message(
                parameters=parameters,
                destination_uri=destination_uri,
                message_type=message_type
            )
            
            # Serialize UMessage to bytes using real up-python
            message_bytes = umessage.SerializeToString()
            
            # Publish to MQTT
            result = self.client.publish(topic, message_bytes, qos=1, retain=False)
            
            if result.rc != mqtt.MQTT_ERR_SUCCESS:
                raise RuntimeError(f"MQTT publish failed with code {result.rc}")
            
            if self.on_status:
                self.on_status(f"✓ uProtocol message published to {topic}")
                
        except Exception as e:
            if self.on_status:
                self.on_status(f"✗ Failed to publish uProtocol message: {e}")
            raise
    
    def subscribe_to_vehicle_data(
        self,
        topic: str,
        handler: Callable[[UMessage], None]
    ) -> None:
        """Subscribe to vehicle data using uProtocol.
        
        Args:
            topic: MQTT topic to subscribe to
            handler: Function to handle received UMessages
        """
        if not self.connected or not self.client:
            raise RuntimeError("Not connected to MQTT broker")
        
        # Store handler
        self.message_handlers[topic] = handler
        
        # Subscribe to topic
        result = self.client.subscribe(topic, qos=1)
        
        if result[0] != mqtt.MQTT_ERR_SUCCESS:
            raise RuntimeError(f"MQTT subscribe failed with code {result[0]}")
        
        if self.on_status:
            self.on_status(f"✓ Subscribed to uProtocol messages on {topic}")
    
    def _on_connect(self, client, userdata, flags, rc):
        """Called when connected to MQTT broker."""
        if rc == 0:
            self.connected = True
            if self.on_status:
                self.on_status(f"✓ Connected to MQTT broker {self.broker}:{self.port}")
        else:
            self.connected = False
            error_codes = {
                1: "incorrect protocol version",
                2: "invalid client identifier",
                3: "server unavailable",
                4: "bad username or password",
                5: "not authorised"
            }
            error_desc = error_codes.get(rc, f"unknown error (code {rc})")
            if self.on_status:
                self.on_status(f"✗ MQTT connection failed: {error_desc}")
    
    def _on_disconnect(self, client, userdata, rc):
        """Called when disconnected from MQTT broker."""
        self.connected = False
        if rc != 0:
            if self.on_status:
                self.on_status(f"✗ MQTT disconnected unexpectedly (code {rc})")
    
    def _on_message(self, client, userdata, msg):
        """Called when a message is received."""
        try:
            # Deserialize UMessage using real up-python
            umessage = UMessage()
            umessage.ParseFromString(msg.payload)
            
            # Find appropriate handler
            topic = msg.topic
            if topic in self.message_handlers:
                self.message_handlers[topic](umessage)
            else:
                if self.on_status:
                    self.on_status(f"ℹ Received uProtocol message on {topic} (no handler)")
                    
        except Exception as e:
            if self.on_status:
                self.on_status(f"✗ Failed to process uProtocol message: {e}")
    
    def _on_publish(self, client, userdata, mid):
        """Called when a message is published."""
        if self.on_status:
            self.on_status("✓ uProtocol message published successfully")
    
    def is_connected(self) -> bool:
        """Check if connected to MQTT broker."""
        return self.connected and self.client is not None
    
    def get_connection_info(self) -> Dict[str, Any]:
        """Get connection information."""
        return {
            "broker": self.broker,
            "port": self.port,
            "client_id": self.client_id,
            "connected": self.connected,
            "username": self.username is not None
        }
