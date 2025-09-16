# ClusterDataInjector Architecture

## Overview

ClusterDataInjector has been reorganized into a clean, modular architecture that separates concerns and makes the codebase more maintainable and extensible. The application follows a layered architecture pattern with clear separation between UI, business logic, and communication layers.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    Main Entry Point                        │
│                   (main.py)                               │
└─────────────────────┬───────────────────────────────────────┘
                      │
┌─────────────────────┴───────────────────────────────────────┐
│                    Core Layer                              │
│  ┌─────────────────┐ ┌─────────────────┐ ┌──────────────┐ │
│  │ AppController   │ │ ConfigManager   │ │DataCollector │ │
│  │                 │ │                 │ │              │ │
│  │ - Orchestrates  │ │ - Loads configs │ │ - Collects   │ │
│  │   app logic     │ │ - Manages       │ │   UI data    │ │
│  │ - Handles mock  │ │   settings      │ │ - Processes  │ │
│  │   data          │ │ - Env overrides │ │   values     │ │
│  └─────────────────┘ └─────────────────┘ └──────────────┘ │
└─────────────────────┬───────────────────────────────────────┘
                      │
┌─────────────────────┴───────────────────────────────────────┐
│                  Communication Layer                       │
│  ┌─────────────────┐ ┌─────────────────┐ ┌──────────────┐ │
│  │ TransportManager│ │   MQTTClient    │ │  FileOutput  │ │
│  │                 │ │                 │ │              │ │
│  │ - Coordinates   │ │ - MQTT protocol │ │ - File I/O   │ │
│  │   transports    │ │ - Connection    │ │ - Atomic     │ │
│  │ - Status mgmt   │ │   management    │ │   writes     │ │
│  │ - Mode routing  │ │ - Authentication│ │ - Incremental│ │
│  └─────────────────┘ └─────────────────┘ └──────────────┘ │
└─────────────────────┬───────────────────────────────────────┘
                      │
┌─────────────────────┴───────────────────────────────────────┐
│                      UI Layer                              │
│  ┌─────────────────┐ ┌─────────────────┐ ┌──────────────┐ │
│  │  MainWindow     │ │ParameterForms   │ │ MQTTPanels   │ │
│  │                 │ │                 │ │              │ │
│  │ - Window mgmt   │ │ - Dynamic forms │ │ - MQTT UI    │ │
│  │ - Event routing │ │ - Sliders/      │ │ - Settings   │ │
│  │ - Component     │ │   dropdowns     │ │ - Terminal   │ │
│  │   coordination  │ │ - Validation    │ │ - Status     │ │
│  └─────────────────┘ └─────────────────┘ └──────────────┘ │
│  ┌─────────────────┐                                     │
│  │ StatusDisplay   │                                     │
│  │                 │                                     │
│  │ - Status bar    │                                     │
│  │ - Notifications │                                     │
│  └─────────────────┘                                     │
└─────────────────────────────────────────────────────────────┘
```

## Module Structure

### Core Layer (`cluster_data_injector/core/`)

The core layer contains the main business logic and application orchestration.

#### `AppController`
- **Purpose**: Main application controller that orchestrates all components
- **Responsibilities**:
  - Data collection and processing
  - Mock data generation
  - Transport coordination
  - Status notifications
- **Key Methods**:
  - `send_data()`: Send collected data via specified mode
  - `generate_mock_data()`: Generate random vehicle data
  - `start_mock_data()` / `stop_mock_data()`: Control mock data flow
  - `connect_mqtt()` / `disconnect_mqtt()`: MQTT connection management

#### `ConfigManager`
- **Purpose**: Centralized configuration management
- **Responsibilities**:
  - Loading configuration files
  - Environment variable overrides
  - Configuration validation
  - Settings persistence
- **Key Methods**:
  - `get_logging_level()`: Get logging configuration
  - `get_output_mode()`: Get output mode setting
  - `save_mqtt_config()`: Save MQTT settings

#### `DataCollector`
- **Purpose**: Data collection and processing from UI
- **Responsibilities**:
  - Collecting values from UI variables
  - Type conversion and validation
  - Data structure formatting
- **Key Methods**:
  - `collect_values()`: Main data collection method
  - `_get_var_value()`: Extract and convert UI variable values

### Communication Layer (`cluster_data_injector/communication/`)

The communication layer handles all external communication and data output.

#### `TransportManager`
- **Purpose**: Coordinates all output transports
- **Responsibilities**:
  - Transport initialization
  - Mode-based routing
  - Status monitoring
  - Connection management
- **Key Methods**:
  - `send_data()`: Route data to appropriate transports
  - `connect_mqtt()` / `disconnect_mqtt()`: MQTT management
  - `is_mqtt_connected()`: Connection status checking

#### `MQTTClient`
- **Purpose**: MQTT protocol implementation
- **Responsibilities**:
  - MQTT broker connections
  - Message publishing
  - Authentication handling
  - TLS/SSL support
- **Key Methods**:
  - `connect()`: Establish MQTT connection
  - `publish()`: Send messages to broker
  - `disconnect()`: Close connection

#### `FileOutput`
- **Purpose**: File-based data output
- **Responsibilities**:
  - JSON file writing
  - Incremental file naming
  - Atomic writes
  - Directory management
- **Key Methods**:
  - `publish()`: Write data to file
  - `_atomic_write()`: Ensure atomic file operations

### UI Layer (`cluster_data_injector/ui/`)

The UI layer contains all user interface components.

#### `MainWindow`
- **Purpose**: Main application window and coordinator
- **Responsibilities**:
  - Window management
  - Component coordination
  - Event routing
  - Layout management
- **Key Methods**:
  - `run()`: Start main application loop
  - `_on_send()`: Handle send button clicks
  - `_toggle_mqtt_panels()`: Show/hide MQTT panels

#### `ParameterFormBuilder`
- **Purpose**: Dynamic parameter form generation
- **Responsibilities**:
  - Building UI forms from configuration
  - Slider, dropdown, radio button creation
  - Input validation
  - Variable management
- **Key Methods**:
  - `_build_forms()`: Create all parameter forms
  - `_create_field()`: Create individual form fields
  - `get_tab_vars()`: Get all UI variables

#### `MQTTSettingsPanel`
- **Purpose**: MQTT connection settings and controls
- **Responsibilities**:
  - Broker configuration
  - Authentication dialog
  - Connection status display
  - Settings persistence
- **Key Methods**:
  - `_connect_mqtt()`: Handle MQTT connection
  - `_show_login_window()`: Display auth dialog
  - `update_connection_status()`: Update UI state

#### `MQTTTerminalPanel`
- **Purpose**: MQTT terminal output display
- **Responsibilities**:
  - Message logging
  - Status display
  - Terminal-style interface
- **Key Methods**:
  - `add_message()`: Add messages to terminal
  - `show()` / `hide()`: Panel visibility control

#### `StatusDisplay`
- **Purpose**: Application status display
- **Responsibilities**:
  - Status bar management
  - Message display
  - Status tracking
- **Key Methods**:
  - `set_status()`: Update status message
  - `get_status()`: Get current status

## Data Flow

### 1. Application Startup
```
main.py → ConfigManager → AppController → MainWindow → UI Components
```

### 2. Data Collection
```
User Input → ParameterForms → DataCollector → AppController
```

### 3. Data Output
```
AppController → TransportManager → MQTTClient/FileOutput → External Systems
```

### 4. Status Updates
```
Components → AppController → MainWindow → StatusDisplay/MQTTTerminal
```

## Key Design Patterns

### 1. **Layered Architecture**
- Clear separation between UI, business logic, and communication
- Each layer has well-defined responsibilities
- Dependencies flow downward (UI → Core → Communication)

### 2. **Dependency Injection**
- Components receive dependencies through constructors
- Easy to test and mock dependencies
- Loose coupling between components

### 3. **Observer Pattern**
- Status callbacks for component communication
- UI updates based on application state changes
- Event-driven architecture

### 4. **Strategy Pattern**
- Different output modes (file, MQTT, both)
- Pluggable transport implementations
- Configurable behavior

### 5. **Factory Pattern**
- Dynamic UI component creation based on configuration
- Parameter form generation
- Transport instantiation

## Configuration Management

### Configuration Files
- `config/config.json`: Main application settings
- `config/mqtt_config.json`: MQTT broker settings
- `config/parameters.json`: Parameter definitions

### Environment Variables
- `MQTT_BROKER`: Override MQTT broker hostname
- `MQTT_PORT`: Override MQTT broker port
- `MQTT_TOPIC`: Override MQTT topic

### Runtime Configuration
- MQTT credentials (not stored in files)
- UI state management
- Connection status

## Error Handling

### Error Propagation
- Errors bubble up through the call stack
- Status callbacks notify UI of errors
- Graceful degradation when possible

### Error Types
- **Configuration Errors**: Invalid config files or missing parameters
- **Connection Errors**: MQTT broker connection failures
- **Data Errors**: Invalid user input or data processing failures
- **File Errors**: File system access or write failures

## Threading Model

### Background Operations
- MQTT connections (non-blocking)
- Data sending (non-blocking)
- Mock data generation (background thread)

### UI Thread Safety
- All UI updates scheduled on main thread
- Status callbacks use `root.after()` for thread safety
- Thread-safe communication between components

## Extensibility

### Adding New Output Transports
1. Create new transport class in `communication/`
2. Implement required interface methods
3. Add to `TransportManager`
4. Update configuration schema

### Adding New UI Components
1. Create component class in `ui/`
2. Implement show/hide methods
3. Add to `MainWindow` layout
4. Wire up event handlers

### Adding New Parameter Types
1. Update `ParameterFormBuilder`
2. Add validation logic
3. Update `DataCollector` processing
4. Update configuration schema

## Testing Strategy

### Unit Testing
- Test individual components in isolation
- Mock dependencies for clean testing
- Test error conditions and edge cases

### Integration Testing
- Test component interactions
- Test data flow through the system
- Test configuration loading and validation

### UI Testing
- Test form generation and validation
- Test user interactions
- Test status updates and notifications

## Performance Considerations

### Memory Management
- Lazy loading of UI components
- Proper cleanup of resources
- Efficient data structures

### Network Efficiency
- Compact JSON for MQTT
- Connection pooling
- Retry logic with backoff

### UI Responsiveness
- Background operations
- Progress indicators
- Non-blocking operations

## Security Considerations

### Credential Management
- No stored passwords in files
- Runtime-only credential storage
- Secure input fields

### Network Security
- TLS/SSL support for MQTT
- Certificate validation
- Secure authentication

### Data Privacy
- No sensitive data logging
- Secure file permissions
- Input validation and sanitization

## Migration from Old Structure

### Key Changes
1. **Main Logic**: Moved from `main.py` to `AppController`
2. **UI Components**: Separated into dedicated modules
3. **Communication**: Centralized in `TransportManager`
4. **Configuration**: Centralized in `ConfigManager`

### Backward Compatibility
- Same configuration file formats
- Same command-line interface
- Same executable behavior
- Same feature set

### Benefits of New Structure
- **Maintainability**: Clear separation of concerns
- **Testability**: Isolated components
- **Extensibility**: Easy to add new features
- **Readability**: Self-documenting code structure
- **Debugging**: Easier to trace issues
