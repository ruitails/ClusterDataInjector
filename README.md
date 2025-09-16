# ClusterDataInjector

A professional Tkinter-based GUI application for collecting vehicle parameters and outputting them to file and/or MQTT. Features real-time data collection, mock data generation, and comprehensive MQTT integration with secure authentication.

## 🚗 Features

### Core Functionality
- **Model-driven UI**: Define parameters in `config/parameters.json` with rich UI controls
- **Dual Output Modes**: File and/or MQTT output with real-time switching
- **Incremental File Output**: Automatic numbering (MockData1.json, MockData2.json, etc.)
- **Mock Data Generation**: Continuous random data generation for testing
- **Professional GUI**: Modern Tkinter interface with sliders, dropdowns, and radio buttons

### Parameter Types & UI Controls
- **Choice Fields**: Dropdown menus and radio buttons (Vehicle Type, Gear, Speed Unit, etc.)
- **Sliders**: Interactive sliders for numeric values (Speed, RPM, Temperature, Battery, etc.)
- **Text Input**: Manual entry with validation
- **Boolean Toggles**: Checkboxes for on/off states
- **Default Values**: Smart defaults (Gear defaults to "P", etc.)

### MQTT Integration
- **Secure Authentication**: Runtime login window (no stored passwords)
- **TLS/SSL Support**: Encrypted connections to cloud brokers
- **Real-time Status**: Connection status indicators and terminal feedback
- **Configurable Settings**: Editable broker IP, port, topic, QoS
- **Connection Management**: Manual connect/disconnect with retry logic

### Advanced Features
- **Resource Bundling**: Standalone executable with all dependencies
- **Cross-platform**: Windows batch files and Linux/macOS Makefile
- **Threading**: Non-blocking UI with background operations
- **Error Handling**: Comprehensive error reporting and recovery
- **Logging**: Structured logging with configurable levels

## 📦 Installation

### Prerequisites
- Python 3.8+ (tested with Python 3.13)
- pip package manager

### Install Dependencies
```bash
# Install required packages
pip install -r requirements.txt

# Or install from source
pip install -e .
```

### Required Packages
- `paho-mqtt>=1.6,<2.0` - MQTT client library
- `typing-extensions>=4.7` - Type hints support
- `pyinstaller>=6.0` - Executable building

## 🚀 Usage

### Running the Application

#### Development Mode
```bash
# Run from source
python -m cluster_data_injector

# Or use build scripts
make run                    # Linux/macOS
make.bat run               # Windows
```

#### Standalone Executable
```bash
# Run the compiled executable
./ClusterDataInjector.exe  # Windows
```

### Basic Workflow

1. **Configure Parameters**: Edit `config/parameters.json` to define vehicle parameters
2. **Set Output Mode**: Choose "Save to File" or "Send via MQTT" 
3. **Configure MQTT** (if using MQTT):
   - Enter broker details in the settings panel
   - Click "Set Credentials" for authentication (optional)
   - Click "Connect" to establish connection
4. **Collect Data**: Use the GUI to input vehicle parameters
5. **Send Data**: Click "Send" to output data via selected method
6. **Mock Data** (optional): Click "Start Mock Data" for continuous testing

## 📁 Project Structure

```
ClusterDataInjector/
├── ClusterDataInjector.exe        # Standalone executable (Windows)
├── make.bat                       # Windows build script
├── Makefile                       # Linux/macOS build script
├── requirements.txt               # Python dependencies
├── README.md                      # This file
├── .gitignore                     # Git ignore rules
├── config/                        # Configuration files
│   ├── config.json               # Main application config
│   ├── mqtt_config.json          # MQTT broker settings
│   └── parameters.json           # Vehicle parameter definitions
├── out/                          # Output directory (auto-created)
│   ├── MockData1.json            # Incremental file outputs
│   ├── MockData2.json
│   └── ...
├── resources/                    # Static assets
│   └── icon.ico                  # Application icon
└── cluster_data_injector/        # Main package
    ├── __init__.py
    ├── __main__.py               # Package entry point
    ├── main.py                   # Application entry point
    ├── app/                      # Application logic
    │   ├── __init__.py
    │   ├── controller.py         # Main controller
    │   ├── data_collector.py     # Data collection logic
    │   └── logging_setup.py      # Logging configuration
    ├── view/                     # UI components
    │   ├── __init__.py
    │   ├── builder.py            # Dynamic UI builder
    │   └── validators.py         # Input validation
    ├── schema/                   # Data definitions
    │   ├── __init__.py
    │   ├── loader.py             # Configuration loader
    │   └── param_types.py        # Parameter type definitions
    └── outputs/                  # Output transports
        ├── __init__.py
        ├── base.py               # Transport interface
        ├── file_output.py        # File output with incremental naming
        └── mqtt_output.py        # MQTT output with secure auth
```

## ⚙️ Configuration

### Main Configuration (`config/config.json`)
```json
{
  "mode": "file",                    // Output mode: "file", "mqtt", or "both"
  "flatten_output": true,            // Flatten nested JSON structure
  "logging": {
    "level": "INFO"                  // Logging level: DEBUG, INFO, WARNING, ERROR
  },
  "file": {
    "path": "out/MockData.json",     // Output file path template
    "indent": 2,                     // JSON indentation
    "ensure_dir": true,              // Create output directory
    "incremental": true              // Enable incremental naming
  }
}
```

### MQTT Configuration (`config/mqtt_config.json`)
```json
{
  "broker": "your-broker.com",       // MQTT broker hostname
  "port": 8883,                      // MQTT port (1883 for non-TLS, 8883 for TLS)
  "topic": "vehicle/parameters",     // MQTT topic
  "qos": 0,                          // Quality of Service (0, 1, or 2)
  "retain": false,                   // Retain messages
  "client_id": "cluster_data_injector_001",
  "keepalive": 60,                   // Keep-alive interval
  "transport": "tcp",                // Transport protocol
  "tls": {
    "enabled": true,                 // Enable TLS/SSL
    "ca_certs": null,                // CA certificate file
    "certfile": null,                // Client certificate
    "keyfile": null,                 // Client private key
    "insecure": false                // Skip certificate verification
  }
}
```

### Parameter Definition (`config/parameters.json`)
```json
{
  "Main": {
    "TypeOfVehicle": {
      "type": "choice:int",
      "label": "Type of Vehicle",
      "choices": [
        {"label": "Petrol", "value": 0},
        {"label": "Electric", "value": 1}
      ],
      "ui": "select",
      "default": 0,
      "required": true
    },
    "Gear": {
      "type": "choice:string",
      "label": "Gear",
      "choices": ["P", "R", "N", "D"],
      "ui": "radio",
      "default": "P",
      "required": true
    }
  },
  "Engine": {
    "Speed": {
      "type": "int",
      "min": 0,
      "max": 260,
      "default": 0,
      "ui": "slider"
    },
    "RPM": {
      "type": "float",
      "min": 0,
      "max": 6.0,
      "default": 0.0,
      "ui": "slider"
    }
  }
}
```

## 🔧 Development

### Build Scripts

#### Linux/macOS
```bash
# Install development dependencies
make install-dev

# Run linting
make lint

# Format code
make format

# Clean build artifacts
make clean

# Build executable
make build-win
```

#### Windows
```cmd
REM Install development dependencies
make.bat install-dev

REM Run linting
make.bat lint

REM Format code
make.bat format

REM Clean build artifacts
make.bat clean

REM Build executable
make.bat build-win
```

### Building Executable

#### Windows
```cmd
# Using build script
make.bat build-win

# Manual build
python -m PyInstaller --noconfirm --onefile --windowed \
  --name ClusterDataInjector \
  --icon resources/icon.ico \
  --add-data "config;config" \
  --add-data "resources;resources" \
  --add-data "cluster_data_injector;cluster_data_injector" \
  --distpath . \
  cluster_data_injector/main.py
```

## 🌐 MQTT Integration

### Supported Brokers
- **HiveMQ Cloud**: Pre-configured for cloud deployment
- **Eclipse Mosquitto**: Local development
- **AWS IoT Core**: Enterprise cloud solutions
- **Any MQTT 3.1.1 broker**: Full protocol compliance

### Security Features
- **TLS/SSL Encryption**: Secure connections to cloud brokers
- **Runtime Authentication**: No stored credentials in files
- **Optional Login**: Support for anonymous connections
- **Certificate Validation**: Full certificate chain verification

### Connection Management
- **Manual Control**: Connect/disconnect on demand
- **Status Indicators**: Visual connection status (Green/Yellow/Red)
- **Error Handling**: Comprehensive error reporting
- **Retry Logic**: Automatic reconnection with backoff

## 📊 Output Formats

### File Output
- **Location**: `out/` directory
- **Naming**: `MockData1.json`, `MockData2.json`, etc.
- **Format**: Pretty-printed JSON with 2-space indentation
- **Atomic Writes**: Temporary files prevent corruption

### MQTT Output
- **Format**: Compact JSON for efficient transmission
- **Topic**: Configurable (default: `vehicle/parameters`)
- **QoS**: Configurable (0, 1, or 2)
- **Retain**: Optional message retention

### Sample Output
```json
{
  "TypeOfVehicle": 0,
  "Gear": "P",
  "Speed": 65,
  "SpeedUnit": "km/h",
  "RPM": 2.3,
  "Economy": "Normal",
  "AmbientTemperature": 22,
  "EngineTemperature": 90,
  "Battery": 85,
  "Range": 320,
  "CruiseControl": false,
  "ShareLocation": true,
  "TemperatureUnit": 0
}
```

## 🔒 Security

### Credential Management
- **No Stored Passwords**: Credentials entered at runtime
- **Memory-Only Storage**: Credentials not persisted to disk
- **Optional Authentication**: Support for anonymous connections
- **Secure Input**: Password fields are masked

### Network Security
- **TLS/SSL**: Encrypted connections to MQTT brokers
- **Certificate Validation**: Full certificate chain verification
- **Secure Defaults**: TLS enabled by default for cloud brokers

## 🐛 Troubleshooting

### Common Issues

#### MQTT Connection Failed
- Check broker URL and port
- Verify TLS settings match broker configuration
- Ensure credentials are correct (if required)
- Check network connectivity

#### File Output Not Working
- Verify `out/` directory permissions
- Check disk space availability
- Ensure JSON data is valid

#### Executable Not Running
- Verify all dependencies are installed
- Check Windows Defender/antivirus settings
- Run from command line to see error messages

### Debug Mode
```bash
# Enable debug logging
export LOG_LEVEL=DEBUG
python -m cluster_data_injector
```

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📞 Support

For issues and questions:
1. Check the troubleshooting section
2. Review the configuration examples
3. Open an issue on GitHub
4. Check the logs for error details

---

**ClusterDataInjector** - Professional vehicle data collection and transmission tool 🚗📡