# ClusterDataInjector - Technology Summary

## Main Technologies

### **Core Platform**
- **Python 3.8+** - Programming language
- **Tkinter** - Desktop GUI framework
- **JSON** - Data format and configuration

### **Communication**
- **MQTT Protocol** - IoT messaging
- **paho-mqtt** - MQTT client library
- **TLS/SSL** - Secure connections

### **Build & Deployment**
- **PyInstaller** - Create standalone executable
- **Cross-platform** - Windows, Linux, macOS

### **Development Tools**
- **Ruff** - Code linting
- **Black** - Code formatting
- **MyPy** - Type checking

## How It Works

### **1. Configuration-Driven UI**
- JSON files define parameters and UI layout
- Dynamic widget generation (sliders, dropdowns, radio buttons)
- No hardcoded interface elements

### **2. Data Collection**
- Collects vehicle parameters through GUI
- Validates input data
- Converts to structured JSON format

### **3. Dual Output Modes**
- **File Output**: Saves to incremental JSON files
- **MQTT Output**: Real-time transmission to IoT brokers

### **4. Real-Time Features**
- Mock data generation for testing
- Live connection status monitoring
- Background threading for non-blocking UI

## Key Benefits

- **Model-Driven**: Add parameters by editing JSON files
- **Secure**: Runtime authentication, no stored passwords
- **Professional**: Modern GUI with comprehensive error handling
- **Portable**: Single executable file, no installation required
- **Flexible**: Switch between file and MQTT output modes

## Architecture

```
JSON Config → Dynamic UI → Data Collection → Output (File/MQTT)
     ↓              ↓            ↓              ↓
Parameters    Tkinter      Validation    paho-mqtt
Settings      Widgets      Threading     File I/O
```

## Technology Stack Overview

| Layer | Technology | Purpose |
|-------|------------|---------|
| **UI** | Tkinter | Desktop interface |
| **Logic** | Python | Application logic |
| **Data** | JSON | Configuration & output |
| **Communication** | MQTT | IoT messaging |
| **Build** | PyInstaller | Executable creation |
| **Quality** | Ruff/Black/MyPy | Code standards |
