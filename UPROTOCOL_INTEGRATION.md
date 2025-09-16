# uProtocol Integration for ClusterDataInjector

## 🎯 **Integration Complete**

ClusterDataInjector now includes full uProtocol integration, wrapping MQTT messages with standardized uProtocol UMessage format for enhanced interoperability and compliance with automotive communication standards.

## 📦 **What Was Added**

### **New uProtocol Module** (`cluster_data_injector/uprotocol/`)

#### **1. URI Management** (`uri_manager.py`)
- **UUriManager**: Manages UUri creation and validation
- **VehicleURIs**: Predefined URIs for different parameter categories
- **Auto-categorization**: Automatically determines appropriate URI based on parameter content
- **URI parsing**: Converts UUri strings to components

**Example URIs:**
```
uuri://vehicle.clusterdata/main/publish      # Main parameters
uuri://vehicle.clusterdata/engine/publish    # Engine parameters  
uuri://vehicle.clusterdata/battery/publish   # Battery parameters
uuri://vehicle.clusterdata/environment/publish # Environment parameters
```

#### **2. Message Building** (`message_builder.py`)
- **UProtocolMessageBuilder**: Creates uProtocol UMessage objects
- **MessageMetadata**: Configurable message metadata
- **Parameter extraction**: Extracts vehicle parameters from UMessages
- **Message info**: Provides detailed message information

**Features:**
- Automatic message ID generation (UUID)
- Timestamp management
- Priority and TTL configuration
- JSON payload serialization
- Message type support (publish, request, response)

#### **3. MQTT Transport** (`mqtt_transport.py`)
- **UProtocolMQTTTransport**: MQTT transport with uProtocol integration
- **Message serialization**: Converts UMessages to MQTT payloads
- **Message deserialization**: Converts MQTT payloads to UMessages
- **Subscription handling**: Manages uProtocol message subscriptions

#### **4. Simplified Implementation** (`simple_message.py`)
- **Fallback implementation**: Works without full up-python library
- **SimpleUMessage**: Simplified UMessage implementation
- **SimpleUPayload**: Simplified UPayload implementation
- **SimpleUUri**: Simplified UUri implementation
- **JSON serialization**: Uses JSON for message serialization

### **Enhanced MQTT Client** (`communication/mqtt_client.py`)

#### **uProtocol Support**
- **Automatic detection**: Detects uProtocol availability
- **Fallback mode**: Falls back to standard MQTT if uProtocol unavailable
- **Dual publishing**: Supports both uProtocol and standard MQTT publishing
- **Configuration**: `use_uprotocol` flag in MQTTConfig

#### **New Methods**
- `publish_vehicle_data()`: Publishes vehicle data using uProtocol
- `is_uprotocol_enabled()`: Checks if uProtocol is enabled
- `get_connection_info()`: Returns connection info including uProtocol status

### **Updated Transport Manager** (`communication/transport_manager.py`)

#### **uProtocol Integration**
- **Automatic routing**: Routes data through uProtocol when available
- **Backward compatibility**: Falls back to standard MQTT
- **Enhanced status**: Provides uProtocol status information

## 🔧 **How It Works**

### **1. Message Flow**
```
Vehicle Parameters → UProtocolMessageBuilder → UMessage → MQTT Transport → MQTT Broker
```

### **2. uProtocol Message Structure**
```json
{
  "attributes": {
    "id": "uuid",
    "type": 1,
    "priority": 4,
    "ttl": 300,
    "timestamp": 1640995200000,
    "source": "uuri://vehicle.clusterdata/injector",
    "sink": "uuri://vehicle.clusterdata/main"
  },
  "payload": {
    "data": "{\"TypeOfVehicle\": 0, \"Gear\": \"P\", ...}",
    "format": 1,
    "length": 274
  }
}
```

### **3. URI Categorization**
- **Main Parameters**: TypeOfVehicle, Gear, SpeedUnit, Economy
- **Engine Parameters**: Speed, RPM, EngineTemperature, OilPressure
- **Battery Parameters**: Battery, Range, FuelLevel
- **Environment Parameters**: AmbientTemperature, TemperatureUnit, TirePressure

## 🚀 **Usage Examples**

### **Basic Usage**
```python
from cluster_data_injector.uprotocol import UProtocolMessageBuilder, UUriManager

# Create URI manager
uri_manager = UUriManager()

# Create message builder
message_builder = UProtocolMessageBuilder()

# Vehicle parameters
params = {
    "TypeOfVehicle": 0,
    "Gear": "P",
    "Speed": 65,
    "Battery": 85
}

# Create uProtocol message
destination_uri = uri_manager.get_uri_for_parameters(params)
umessage = message_builder.create_vehicle_data_message(
    parameters=params,
    destination_uri=destination_uri,
    message_type="publish"
)

# Serialize for MQTT
message_bytes = umessage.SerializeToString()
```

### **MQTT Integration**
```python
from cluster_data_injector.uprotocol import UProtocolMQTTTransport

# Create transport
transport = UProtocolMQTTTransport(
    broker="localhost",
    port=1883,
    client_id="vehicle_client"
)

# Connect
transport.connect()

# Publish vehicle data
transport.publish_vehicle_data(
    parameters=vehicle_params,
    topic="vehicle/parameters"
)
```

### **Enhanced MQTT Client**
```python
from cluster_data_injector.communication import MQTTClient, MQTTConfig

# Configure with uProtocol
config = MQTTConfig(
    broker="localhost",
    port=1883,
    topic="vehicle/parameters",
    use_uprotocol=True  # Enable uProtocol
)

# Create client
client = MQTTClient(config)

# Connect
client.connect()

# Publish vehicle data (automatically uses uProtocol)
client.publish_vehicle_data(vehicle_parameters)
```

## 📊 **Benefits**

### **1. Standardization**
- **uProtocol compliance**: Follows Eclipse uProtocol specification
- **Interoperability**: Compatible with other uProtocol implementations
- **Future-proof**: Ready for automotive industry standards

### **2. Enhanced Metadata**
- **Message tracking**: Unique message IDs and timestamps
- **Priority handling**: Message priority levels
- **TTL support**: Time-to-live for messages
- **Source tracking**: Clear message source and destination

### **3. Modularity**
- **Fallback support**: Works with or without full uProtocol library
- **Backward compatibility**: Existing MQTT functionality preserved
- **Configurable**: Can enable/disable uProtocol as needed

### **4. Automotive Ready**
- **Vehicle URIs**: Predefined URIs for vehicle parameters
- **Parameter categorization**: Automatic categorization of vehicle data
- **Industry standard**: Follows automotive communication patterns

## 🔄 **Configuration**

### **Enable uProtocol** (Default)
```python
config = MQTTConfig(
    broker="localhost",
    port=1883,
    use_uprotocol=True  # Default: True
)
```

### **Disable uProtocol** (Fallback to standard MQTT)
```python
config = MQTTConfig(
    broker="localhost", 
    port=1883,
    use_uprotocol=False  # Use standard MQTT
)
```

## 🧪 **Testing**

### **Test Results**
```
✅ URI Management - Working
✅ Message Building - Working  
✅ MQTT Integration - Working
```

### **Test Coverage**
- URI creation and parsing
- Message building and serialization
- Parameter extraction
- MQTT transport integration
- Fallback mechanisms

## 📋 **Dependencies**

### **Required**
- `paho-mqtt>=1.6,<2.0` - MQTT client library
- `typing-extensions>=4.7` - Type hints support

### **Optional**
- `up-python>=1.0.0` - Full uProtocol library (auto-detected)
- Falls back to simplified implementation if not available

## 🎉 **Summary**

ClusterDataInjector now provides:

1. **Full uProtocol Integration**: Complete UMessage wrapping for MQTT
2. **Modular Architecture**: Clean separation of concerns
3. **Backward Compatibility**: Existing functionality preserved
4. **Fallback Support**: Works with or without full uProtocol library
5. **Automotive Ready**: Industry-standard communication patterns
6. **Easy Configuration**: Simple enable/disable uProtocol support

The integration transforms your vehicle data collection application into a uProtocol-compliant system while maintaining all existing functionality and providing a clear upgrade path for enhanced interoperability.
