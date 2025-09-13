"""
MQTT client for ClusterDataInjector.

This module provides MQTT communication functionality including:
- Connection management
- Message publishing
- Status monitoring
- Secure authentication
"""

import ssl
import threading
import time
from dataclasses import dataclass
from typing import Optional, Callable

try:
    import paho.mqtt.client as mqtt
except ImportError:
    mqtt = None


@dataclass
class MQTTConfig:
    """Configuration for MQTT connection."""
    broker: str = "localhost"
    port: int = 1883
    topic: str = "vehicle/parameters"
    qos: int = 1
    retain: bool = False
    client_id: str = "cluster_data_injector"
    keepalive: int = 60
    username: Optional[str] = None
    password: Optional[str] = None
    transport: str = "tcp"
    tls_enabled: bool = False
    tls_ca_certs: Optional[str] = None
    tls_certfile: Optional[str] = None
    tls_keyfile: Optional[str] = None
    tls_insecure: bool = False


class MQTTClient:
    """MQTT client with manual connection control."""
    
    def __init__(self, cfg: MQTTConfig, on_status: Optional[Callable[[str], None]] = None) -> None:
        """Initialize MQTT client."""
        if mqtt is None:
            raise RuntimeError("paho-mqtt not installed. Install with 'pip install paho-mqtt'.")

        self._cfg = cfg
        self._on_status = on_status
        self._client = None
        self._connected = False
        self._connection_lock = threading.Lock()
        self._should_connect = False

    def connect(self) -> None:
        """Attempt to connect to the MQTT broker."""
        with self._connection_lock:
            if self._connected:
                return
                
            self._should_connect = True
            
            try:
                # Create new client
                self._client = mqtt.Client(client_id=self._cfg.client_id, transport=self._cfg.transport)
                
                # Set up callbacks
                self._client.on_connect = self._on_connect
                self._client.on_disconnect = self._on_disconnect
                self._client.on_publish = self._on_publish
                
                # Configure authentication
                if self._cfg.username and self._cfg.password:
                    self._client.username_pw_set(self._cfg.username, self._cfg.password)
                    if self._on_status:
                        self._on_status(f"Using credentials: {self._cfg.username}")
                else:
                    if self._on_status:
                        self._on_status("Connecting without credentials (anonymous)")
                
                # Configure TLS if enabled
                if self._cfg.tls_enabled:
                    self._client.tls_set(
                        ca_certs=self._cfg.tls_ca_certs,
                        certfile=self._cfg.tls_certfile,
                        keyfile=self._cfg.tls_keyfile,
                        tls_version=ssl.PROTOCOL_TLS,
                    )
                    self._client.tls_insecure_set(self._cfg.tls_insecure)

                # Connect to broker
                self._client.connect(self._cfg.broker, self._cfg.port, keepalive=self._cfg.keepalive)
                self._client.loop_start()
                
                # Wait for connection with timeout
                start_time = time.time()
                while not self._connected and (time.time() - start_time) < 5.0:
                    time.sleep(0.1)
                
                if not self._connected:
                    raise RuntimeError(f"Failed to connect to MQTT broker {self._cfg.broker}:{self._cfg.port}")
                    
            except Exception as e:
                self._connected = False
                self._should_connect = False
                if self._client:
                    try:
                        self._client.loop_stop()
                        self._client.disconnect()
                    except:
                        pass
                    self._client = None
                raise RuntimeError(f"MQTT connection failed: {e}")

    def _on_connect(self, client, userdata, flags, rc):
        """Called when the broker responds to our connection request."""
        if rc == 0:
            self._connected = True
            broker_info = f"Connected to {self._cfg.broker}:{self._cfg.port}"
            if self._on_status:
                self._on_status(f"✓ {broker_info}")
        else:
            self._connected = False
            self._should_connect = False
            error_codes = {
                1: "incorrect protocol version",
                2: "invalid client identifier", 
                3: "server unavailable",
                4: "bad username or password",
                5: "not authorised"
            }
            error_desc = error_codes.get(rc, f"unknown error (code {rc})")
            error_msg = f"✗ MQTT connection failed: {error_desc}"
            if self._on_status:
                self._on_status(error_msg)

    def _on_disconnect(self, client, userdata, rc):
        """Called when the client disconnects from the broker."""
        self._connected = False
        if rc != 0 and self._should_connect:
            error_msg = f"✗ MQTT disconnected unexpectedly (code {rc})"
            if self._on_status:
                self._on_status(error_msg)

    def _on_publish(self, client, userdata, mid):
        """Called when a message is published."""
        if self._on_status:
            self._on_status("✓ MQTT message published successfully")

    def publish(self, payload: str) -> None:
        """Publish a message to the MQTT broker."""
        with self._connection_lock:
            if not self._connected or not self._client:
                raise RuntimeError("Not connected to MQTT broker")
            
            try:
                # Publish the message
                result = self._client.publish(
                    self._cfg.topic, 
                    payload, 
                    qos=self._cfg.qos, 
                    retain=self._cfg.retain
                )
                
                if result.rc != mqtt.MQTT_ERR_SUCCESS:
                    raise RuntimeError(f"MQTT publish failed with code {result.rc}")
                    
            except Exception as e:
                raise RuntimeError(f"MQTT publish error: {e}")

    def disconnect(self) -> None:
        """Disconnect from the MQTT broker."""
        with self._connection_lock:
            self._should_connect = False
            self._connected = False
            
            if self._client:
                try:
                    # Clear all callbacks
                    self._client.on_connect = None
                    self._client.on_disconnect = None
                    self._client.on_publish = None
                    self._client.on_message = None
                    self._client.on_log = None
                    
                    # Stop and disconnect
                    self._client.loop_stop()
                    self._client.disconnect()
                    time.sleep(0.2)
                    
                except Exception:
                    pass
                finally:
                    self._client = None

    def is_connected(self) -> bool:
        """Check if currently connected to MQTT broker."""
        return self._connected and self._client is not None
