# ClusterDataInjector Specification

## Overview
A Python GUI application built with **tkinter** to collect vehicle parameters.  
The app uses a **model-based approach** where all input parameters are defined in `parameters.json`.  

When the **"Send"** button is pressed, the app will:  
1. Collect parameter values.  
2. Pack them into a dictionary.  
3. Convert them into JSON.  
4. Send them according to the **configured output mode**:
   - Save to file (`output.json`), or
   - Publish via MQTT.  

---

## Requirements
- Python 3.10+
- tkinter (standard library)
- json (standard library)
- pathlib (for config file handling)
- paho-mqtt (`pip install paho-mqtt`)

---

## File Structure
```
├── main.py                # Entry point, loads config, starts app
├── gui.py                 # Dynamically builds GUI from parameters.json
├── handlers.py            # Callback functions (e.g., send_data)
├── config.json            # Configuration (MQTT, mode, etc.)
├── parameters.json        # Defines parameters, types, and tab placement
├── resources/             # Static assets
│   └── icon.ico           # App/executable icon (Windows .ico)
├── utils/
│   ├── __init__.py
│   ├── data_collector.py  # Collects widget values into dict
│   ├── mqtt_client.py     # Handles MQTT setup & publishing
│   ├── file_manager.py    # Handles JSON file output
│   └── param_loader.py    # Loads parameter definitions
└── output.json            # Generated JSON file (if file mode is enabled)
```

---

## Config Files

### General Config (`config.json`)
```json
{
  "mode": "file",  // options: "file" or "mqtt"
  "mqtt": {
    "broker": "localhost",
    "port": 1883,
    "topic": "vehicle/parameters",
    "qos": 1,
    "retain": false,
    "client_id": "cluster_data_injector"
  },
  "file": {
    "path": "output.json"
  }
}
```

### Parameter Config (`parameters.json`)
```json
{
  "Main": {
    "TypeOfVehicle": "Int",
    "Gear": "Char",
    "CruiseControl": "Bool",
    "Location": "Bool"
  },
  "Speed": {
    "SpeedUnit": "String",
    "Speed": "Int"
  },
  "RPM": {
    "RPM": "Float",
    "Economy": "String"
  },
  "Temperature": {
    "TemperatureUnit": "Choice:Int",
    "AmbientTemperature": "Int"
  },
  "Electric": {
    "Battery": "Int",
    "Range": "Int"
  }
}
```

#### Notes on Parameter Types
- `Int` → Textbox with integer validation  
- `Float` → Textbox with float validation  
- `String` → Textbox (free text)  
- `Char` → Textbox (single character validation)  
- `Bool` → Checkbox  
- `Choice:Int` → Radiobuttons (mutually exclusive, e.g. Celsius/Fahrenheit)  

---

## Code Organization

### **main.py**
- Loads both configs.  
- Initializes MQTT client if mode = "mqtt".  
- Loads parameter model from `parameters.json`.  
- Builds GUI dynamically.  
- Runs Tkinter mainloop.  

### **gui.py**
- Dynamically generates tabs & widgets based on `parameters.json`.  
- Uses `StringVar`, `IntVar`, `BooleanVar`, `DoubleVar`.  
- Places "Send" button at bottom-right.  

### **handlers.py**
- Defines `send_data` callback.  
- Uses `data_collector.py` to gather values.  
- Converts dict → JSON.  
- Sends via file or MQTT, depending on config.  

### **utils/data_collector.py**
- Collects values from widget variables.  
- Converts them to Python-native types.  
- Returns dictionary.  

### **utils/mqtt_client.py**
- Loads MQTT configuration.  
- Creates and connects client.  
- Provides `publish_message(payload: str)`.  

### **utils/file_manager.py**
- Saves JSON to file (with indent=2 for readability).  

### **utils/param_loader.py**
- Loads and validates `parameters.json`.  
- Returns structured data for GUI generation.  

---

## Logic

### `send_data`
1. Collect values → dict.  
2. Convert dict → JSON string.  
3. If `mode = "file"` → save JSON to `output.json`.  
4. If `mode = "mqtt"` → publish JSON to configured broker/topic.  

---

## Example Output JSON
```json
{
  "TypeOfVehicle": 1,
  "Gear": "D",
  "SpeedUnit": "km/h",
  "Speed": 120,
  "CruiseControl": true,
  "RPM": 2500.5,
  "Battery": 80,
  "Range": 320,
  "TemperatureUnit": 0,
  "Economy": "Normal",
  "AmbientTemperature": 22,
  "Location": false
}
```

---

## Best Practices
- **Model-driven inputs** → Add/remove parameters by editing `parameters.json` only.  
- **Config-driven outputs** → Switch between file and MQTT with `mode` in `config.json`.  
- Use `tkinter.Variable` classes for clean bindings.  
- Validate input types (Int, Float, Char).  
- Separate GUI from logic (MVC-like structure).  
- Make MQTT client resilient to disconnects.  
- Save file output in human-readable format (`indent=2`).  

---

## Implementation-Ready Addendum (Expanded Spec)

### 1) Naming and scope
- **App name**: ClusterDataInjector
- **Python package/module**: `cluster_data_injector`
- **Purpose**: Collect and inject vehicle/cluster parameters to file or MQTT, driven by model/config.

### 2) Project structure (recommended)
Use a growth-friendly layout with clear responsibilities.

```
├── cluster_data_injector/
│   ├── __init__.py
│   ├── main.py                  # Entry point (loads config, builds UI, starts app)
│   ├── controller.py            # Orchestrates send, validation, and transports
│   ├── resources/               # Static assets for app and executable
│   │   └── icon.ico             # Application icon (.ico for Windows)
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── builder.py           # Build tabs/widgets from parameters.json
│   │   └── validators.py        # Tkinter input validation helpers
│   ├── model/
│   │   ├── __init__.py
│   │   ├── param_types.py       # Type mapping and converters
│   │   ├── loader.py            # Load & validate parameters.json
│   │   └── schema.json          # JSON Schema for parameters.json (optional)
│   ├── transport/
│   │   ├── __init__.py
│   │   ├── base.py              # OutputTransport protocol/ABC
│   │   ├── file_output.py       # File writer implementation
│   │   └── mqtt_output.py       # MQTT publisher implementation
│   └── services/
│       ├── __init__.py
│       ├── data_collector.py    # Collects tk.Variable values → dict (native types)
│       └── logging_setup.py     # Configure logging
├── README.md
├── requirements.txt
└── .env.example
```

Icon usage:
- In Tkinter (Windows), set the window icon: `root.iconbitmap(pathlib.Path("resources/icon.ico"))`.
- For PyInstaller (Windows executable): include the icon with `--icon resources/icon.ico` and bundle resources.

Build executable (PyInstaller example on Windows):

```bash
pyinstaller --noconfirm --onefile --windowed \
  --name ClusterDataInjector \
  --icon resources/icon.ico \
  --add-data "presets;presets" \
  --add-data "resources;resources" \
  cluster_data_injector/main.py
```

### 3) Configuration (`config.json`)
Add robustness and toggles. Support environment overrides for secrets.

```json
{
  "mode": "file",                  // "file" | "mqtt" | "both"
  "flatten_output": true,           // true -> flat dict; false -> nested by tab
  "logging": { "level": "INFO" },
  "mqtt": {
    "broker": "localhost",
    "port": 1883,
    "topic": "vehicle/parameters",
    "qos": 1,
    "retain": false,
    "client_id": "cluster_data_injector",
    "keepalive": 60,
    "username": null,               // can be overridden via env: MQTT_USERNAME
    "password": null,               // env: MQTT_PASSWORD
    "transport": "tcp",            // "tcp" | "websockets"
    "tls": {                        // TLS settings
      "enabled": false,
      "ca_certs": null,
      "certfile": null,
      "keyfile": null,
      "insecure": false
    },
    "last_will": {                  // optional LWT
      "topic": null,
      "payload": null,
      "qos": 1,
      "retain": false
    },
    "reconnect": {                  // auto-reconnect backoff
      "enabled": true,
      "max_delay_sec": 60
    }
  },
  "file": {
    "path": "output/output.json",
    "indent": 2,
    "ensure_dir": true
  }
}
```

- Environment overrides (optional): `MQTT_USERNAME`, `MQTT_PASSWORD`, `MQTT_BROKER`, `MQTT_PORT`, `MQTT_TOPIC`.

### 4) Parameters schema (`parameters.json`)
Support both a minimal string form (backward-compatible) and a rich object form with metadata. Tabs are top-level keys; each contains parameters.

Accepted types: `int`, `float`, `string`, `char`, `bool`, `choice:int`, `choice:string`.

Rich form fields: `type`, `label`, `default`, `required`, `min`, `max`, `step`, `regex`, `unit`, `ui`, `choices`, `visible_when`, `order`, `help`.

Example (rich form):

```json
{
  "Main": {
    "TypeOfVehicle": { "type": "int", "label": "Type of Vehicle", "min": 0, "max": 10, "default": 0, "required": true, "help": "Integer vehicle class ID" },
    "Gear": { "type": "choice:string", "label": "Gear", "choices": ["P","R","N","D"], "ui": "radio", "required": true },
    "CruiseControl": { "type": "bool", "label": "Cruise Control", "default": false },
    "ShareLocation": { "type": "bool", "label": "Share Location", "default": false }
  },
  "Speed": {
    "SpeedUnit": { "type": "choice:string", "choices": ["km/h","mph"], "default": "km/h" },
    "Speed": { "type": "int", "min": 0, "max": 260, "unit": "km/h", "default": 0 }
  },
  "RPM": {
    "RPM": { "type": "float", "min": 0, "max": 9000, "default": 0.0 },
    "Economy": { "type": "choice:string", "choices": ["Eco","Normal","Sport"], "default": "Normal", "visible_when": { "tab": "Main", "key": "TypeOfVehicle", "op": ">=", "value": 0 } }
  },
  "Temperature": {
    "TemperatureUnit": { "type": "choice:int", "choices": [ { "label": "Celsius", "value": 0 }, { "label": "Fahrenheit", "value": 1 } ], "ui": "radio", "default": 0 },
    "AmbientTemperature": { "type": "int", "min": -50, "max": 70, "unit": "°C", "default": 22 }
  },
  "Electric": {
    "Battery": { "type": "int", "min": 0, "max": 100, "unit": "%", "default": 80 },
    "Range": { "type": "int", "min": 0, "max": 1000, "unit": "km", "default": 320 }
  }
}
```

Minimal form (still accepted):

```json
{
  "Main": { "TypeOfVehicle": "Int", "Gear": "Char", "CruiseControl": "Bool", "Location": "Bool" }
}
```

Validation rules:
- `int`/`float`: honor `min`/`max`/`step` when provided.
- `char`: single character; optional `regex` to restrict domain.
- `choice:*`: `choices` may be array of strings or array of `{label, value}`; UI may be `radio` or `select`.
- `required`: must be provided before send; otherwise show validation message and block send.
- `order`: optional integer to control field ordering within a tab.
- `visible_when`: `{ tab, key, op, value }` supports `==`, `!=`, `>`, `>=`, `<`, `<=`.

Optional JSON Schema (`model/schema.json`) can be used to validate the structure at load time.

### 5) Runtime behavior
- Build UI dynamically from `parameters.json`; place a global "Send" button bottom-right and a status bar bottom-left.
- Perform input validation on-the-fly (via `ui/validators.py`) and on submit.
- On "Send":
  - Disable the button, show a spinner/status.
  - Collect values via `services/data_collector.py` (convert to native Python types).
  - Serialize to JSON (ensure ASCII-safe and stable key order).
  - Dispatch via transports in a background thread to keep Tk responsive.
  - Re-enable button; update status with success/failure.
- Logging via `services/logging_setup.py` with level from config; log errors with context.

### 6) Transport abstraction
Define a simple transport interface so outputs are pluggable.

```python
# transport/base.py
from typing import Protocol

class OutputTransport(Protocol):
    def publish(self, payload: str) -> None: ...
```

- `transport/file_output.py`: write atomically; ensure directory exists; respect `indent`.
- `transport/mqtt_output.py`: manage connection lifecycle, background loop, auto-reconnect, optional LWT, handle TLS and credentials.

### 7) Data collection and output shape
- `services/data_collector.py` maps Tk variables to native types based on schema.
- Output JSON shape:
  - If `flatten_output = true` → single-level dict with unique keys across tabs.
  - If `flatten_output = false` → nested dict grouped by tab.

Flat example:

```json
{
  "TypeOfVehicle": 1,
  "Gear": "D",
  "SpeedUnit": "km/h",
  "Speed": 120,
  "CruiseControl": true,
  "RPM": 2500.5,
  "Battery": 80,
  "Range": 320,
  "TemperatureUnit": 0,
  "Economy": "Normal",
  "AmbientTemperature": 22,
  "ShareLocation": false
}
```

Nested example (`flatten_output = false`):

```json
{
  "Main": { "TypeOfVehicle": 1, "Gear": "D", "CruiseControl": true, "ShareLocation": false },
  "Speed": { "SpeedUnit": "km/h", "Speed": 120 },
  "RPM": { "RPM": 2500.5, "Economy": "Normal" },
  "Temperature": { "TemperatureUnit": 0, "AmbientTemperature": 22 },
  "Electric": { "Battery": 80, "Range": 320 }
}
```

### 8) UI/UX guidelines
- Provide buttons: "Send", "Reset to defaults", "Save Preset", "Load Preset".
- Use `label`, `unit`, and `help` from schema to annotate widgets and tooltips.
- Respect `order`; default alphabetical when missing.
- Inline validation feedback; prevent send on invalid fields and focus the first invalid input.
- Status bar shows connection state (MQTT) and last send result.

### 9) Testing and quality
- Unit tests:
  - `model/loader.py`: schema parsing, defaulting, validation errors.
  - `services/data_collector.py`: type conversion and required fields.
  - `transport/file_output.py`: atomic write, indent, error handling.
  - `transport/mqtt_output.py`: publish behavior (mocked client), reconnection policy.
- Static checks: `ruff`/`flake8`, `mypy` (optional but recommended).

### 10) Implementation checklist
1. Create project tree under `cluster_data_injector/`.
2. Add `presets/config.json` and `presets/parameters.json` using examples above.
3. Implement `model/loader.py` (support rich + minimal forms; validate; apply defaults).
4. Implement `ui/builder.py` + `ui/validators.py` (tabs, widgets, validation, order, tooltips).
5. Implement `services/data_collector.py` (convert values to types and enforce required fields).
6. Implement `transport/base.py`, `transport/file_output.py`, `transport/mqtt_output.py`.
7. Implement `controller.py` (wire up send flow; thread dispatch; button state; status updates).
8. Implement `main.py` (load config, build UI, start Tk mainloop; set up logging and MQTT if needed).
9. Add unit tests for loader, collector, and transports.
10. Verify file and MQTT modes, `flatten_output`, and input validation behavior.

