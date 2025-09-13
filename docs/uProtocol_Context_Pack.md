# 📘 Cursor Context Pack: uProtocol + MQTT Integration

## 🔹 Overview of uProtocol
**uProtocol** (by Eclipse) is a **standardized communication protocol** designed for distributed, service-oriented systems (automotive, IoT, cloud).  
It defines a **universal model** for how services discover, address, and exchange messages—independent of transport (MQTT, Kafka, gRPC, etc.) and programming language.

Think of it as a **transport-agnostic “common language”** for services.

---

## 🔹 Core Concepts

### **1. UUri (Universal URI)**
- Identifies services and endpoints consistently.  
- Works like URLs for microservices.  
- Example:  
  ```
  uuri://vehicle.sensors/temperature
  ```

### **2. UPayload**
- Encapsulates the raw data.  
- Includes metadata about content type and encoding.  
- Supports binary, JSON, protobuf, etc.

### **3. UMessage**
- The main communication envelope.  
- Contains:
  - **Header metadata** (sender, receiver, priority, timestamp, correlation ID).  
  - **UPayload** with the actual data.  
- Supports multiple interaction patterns:
  - **Request/Response**  
  - **Publish/Subscribe**  
  - **Notification/Fire-and-forget**

### **4. UTransport**
- Abstracts the underlying network transport.  
- Can be MQTT, Kafka, gRPC, or custom transport.  
- Lets you write once and run across different backends.

### **5. USubscription**
- Manages pub/sub interactions.  
- Services can subscribe to UUris and receive matching UMessages.

---

## 🔹 Why uProtocol?
- Avoids reinventing service discovery, message formats, and request semantics.  
- Ensures **cross-language interoperability** (Java, Python, C++, Rust).  
- Provides **consistent reliability, security, and versioning** across platforms.  
- Especially useful in **automotive, IoT, and distributed cloud systems**.

---

## 🔹 Example Workflow
Imagine **Service A** requesting temperature data from **Service B**:

1. Service A creates a **UMessage**:
   - Destination: `uuri://vehicle.sensors/temperature`  
   - Payload: request parameters  

2. UMessage is sent via **UTransport** (e.g. MQTT).  

3. Service B receives it, processes it, replies with another **UMessage**.  

From the developer’s view:
- You don’t care if the underlying transport is MQTT, Kafka, or gRPC.  
- The **envelope + addressing + interaction pattern** remain the same.  

---

## 🔹 Python Integration (up-python)
Eclipse provides [**up-python**](https://github.com/eclipse-uprotocol/up-python), a Python implementation of uProtocol.  
It lets you:
- Create and handle **UMessage** and **UPayload** objects.  
- Encode/decode messages according to the spec.  
- Use MQTT as a backend transport while keeping uProtocol semantics.

---

## 🔹 Example Code Snippet (Python + MQTT)

```python
from up_python.message.umessage import UMessage
from up_python.message.upayload import UPayload
from up_python.uri.uuri import UUri
from up_python.transport.mqtt import MqttTransport

# Setup transport (MQTT broker)
transport = MqttTransport(broker="mqtt://localhost:1883")

# Define destination
dest = UUri("uuri://vehicle.sensors/temperature")

# Create payload
payload = UPayload(content_type="application/json", data={"unit": "C"})

# Build UMessage
msg = UMessage(
    source=UUri("uuri://vehicle.client"),
    sink=dest,
    payload=payload,
)

# Send message via MQTT transport
transport.send(msg)

# Subscribe to responses
def on_message(received_msg: UMessage):
    print("Received:", received_msg.payload.data)

transport.subscribe("uuri://vehicle.client", on_message)
```

---

## 🔹 Integration Goal (Your Case)
You want to:
- Use **MQTT** as the transport layer.  
- Wrap your file transfers inside **uProtocol UMessages** rather than sending raw MQTT payloads.  
- Benefit from uProtocol’s:
  - **Standardized metadata**  
  - **Addressing (UUri)**  
  - **Interaction patterns (req/resp, pub/sub)**  

---

## 🔹 Key Repos
- **uProtocol Specification** → [up-spec](https://github.com/eclipse-uprotocol/up-spec)  
- **Python Implementation** → [up-python](https://github.com/eclipse-uprotocol/up-python)  
- **Java Implementation** → [up-java](https://github.com/eclipse-uprotocol/up-java)  

---

## 🔹 Extract from uProtocol Specification (up-spec)

The `up-spec` repository defines the **core specification** of uProtocol.  
Some highlights include:

1. **UUri Structure**  
   - Syntax: `uuri://<authority>/<resource>/<operation>`  
   - Identifies endpoints, resources, or events.

2. **UMessage Envelope**  
   - Required fields: `id`, `source`, `sink`, `priority`, `ttl`, `payload`.  
   - Optional: correlation ID, trace info, auth tokens.

3. **Interaction Patterns**  
   - Request/Response → synchronous or async service calls.  
   - Publish/Subscribe → events broadcast to multiple subscribers.  
   - Notification → fire-and-forget one-way messages.

4. **Payload Types**  
   - Binary, JSON, Protobuf, Avro, etc.  
   - Identified by MIME-like `content-type` field.

5. **Transport Independence**  
   - The spec never mandates MQTT/Kafka/etc.  
   - Instead, defines required mapping so transports can implement uProtocol semantics consistently.

---

✅ With this context, you can ask Cursor to:
- Scaffold Python bindings for your MQTT + uProtocol integration.  
- Generate wrappers like `send_file(uri, filepath)` using UMessage.  
- Map your existing MQTT topics to UUri identifiers.  
