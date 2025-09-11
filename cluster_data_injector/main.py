from __future__ import annotations

import json
import os
import sys
import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import ttk, messagebox

try:
    from .schema.loader import load_config, load_parameters
    from .app.logging_setup import configure_logging
    from .view.builder import build_ui
    from .app.controller import Controller
    from .outputs.file_output import FileOutput
    from .outputs.mqtt_output import MQTTConfig, MQTTOutput
except ImportError:
    # Fallback for direct execution
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent))
    
    from cluster_data_injector.schema.loader import load_config, load_parameters
    from cluster_data_injector.app.logging_setup import configure_logging
    from cluster_data_injector.view.builder import build_ui
    from cluster_data_injector.app.controller import Controller
    from cluster_data_injector.outputs.file_output import FileOutput
    from cluster_data_injector.outputs.mqtt_output import MQTTConfig, MQTTOutput


def get_resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller"""
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        # Development mode
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def main() -> None:
    # Get the correct base path for resources
    if getattr(sys, 'frozen', False):
        # Running as compiled executable
        base = Path(sys.executable).parent
    else:
        # Running as script
        base = Path(__file__).parent

    cfg = load_config(Path(get_resource_path("config/config.json")))
    
    # Load MQTT broker configuration
    broker_config_path = get_resource_path("config/mqtt_config.json")
    try:
        with open(broker_config_path, 'r') as f:
            mqtt_cfg = json.load(f)
    except FileNotFoundError:
        # Fallback to default MQTT config if mqtt_config.json doesn't exist
        mqtt_cfg = {
            "broker": "localhost",
            "port": 1883,
            "topic": "vehicle/parameters",
            "qos": 1,
            "retain": False,
            "client_id": "cluster_data_injector",
            "keepalive": 60,
            "username": None,
            "password": None,
            "transport": "tcp",
            "tls": {"enabled": False}
        }
    
    # Apply environment variable overrides to MQTT config (no credentials)
    mqtt_cfg["broker"] = os.getenv("MQTT_BROKER", mqtt_cfg.get("broker"))
    mqtt_cfg["port"] = int(os.getenv("MQTT_PORT", mqtt_cfg.get("port", 1883)))
    mqtt_cfg["topic"] = os.getenv("MQTT_TOPIC", mqtt_cfg.get("topic"))
    configure_logging(cfg.get("logging", {}).get("level", "INFO"))

    params = load_parameters(Path(get_resource_path("config/parameters.json")))

    root = tk.Tk()
    root.title("ClusterDataInjector")
    icon_path = Path(get_resource_path("resources/icon.ico"))
    if icon_path.exists():
        try:
            root.iconbitmap(icon_path)
        except Exception:
            pass

    notebook, tab_vars = build_ui(root, params)

    status_var = tk.StringVar(value="Ready")
    status_bar = ttk.Label(root, textvariable=status_var, anchor="w")
    status_bar.pack(fill=tk.X, side=tk.BOTTOM)

    # MQTT status variables (needed for callback)
    mqtt_status_var = tk.StringVar(value="Not connected")
    mqtt_error_var = tk.StringVar()
    mqtt_connected = False  # Track connection state
    mqtt_connecting = False  # Track if connection is in progress
    
    # Mock data state
    mock_data_running = False  # Track if mock data is running
    mock_data_thread = None  # Thread for mock data loop
    
    # Runtime MQTT credentials (not stored in files)
    mqtt_runtime_username = None
    mqtt_runtime_password = None
    
    # Mock data generator
    def generate_mock_data():
        """Generate random vehicle data for testing"""
        import random
        import time
        
        # Generate random values based on parameter definitions
        mock_data = {
            "TypeOfVehicle": random.choice([0, 1]),  # Petrol or Electric
            "Gear": random.choice(["P", "R", "N", "D"]),  # Gear selection
            "Speed": random.randint(0, 260),
            "SpeedUnit": random.choice(["km/h", "mph"]),  # Speed unit
            "RPM": round(random.uniform(0.0, 6.0), 1),
            "Economy": random.choice(["Eco", "Normal", "Sport"]),  # Economy mode
            "AmbientTemperature": random.randint(-20, 50),
            "EngineTemperature": random.randint(70, 120),
            "Battery": random.randint(0, 100),
            "Range": random.randint(50, 500),
            "FuelLevel": random.randint(0, 100),
            "OilPressure": random.randint(1, 5),
            "BrakeFluid": random.randint(0, 100),
            "CoolantLevel": random.randint(0, 100),
            "TirePressure": round(random.uniform(25.0, 35.0), 1),
            "CruiseControl": random.choice([True, False]),
            "ShareLocation": random.choice([True, False]),
            "TemperatureUnit": random.choice([0, 1]),  # Celsius or Fahrenheit
            "Timestamp": int(time.time())
        }
        return mock_data

    def mock_data_loop():
        """Continuously send mock data to MQTT broker"""
        nonlocal mock_data_running
        import time
        
        while mock_data_running:
            try:
                # Generate mock data
                mock_data = generate_mock_data()
                
                # Send via MQTT
                if mqtt_transport and mqtt_connected:
                    json_data = json.dumps(mock_data, indent=2)
                    mqtt_transport.publish(json_data)
                    
                    # Create a comprehensive status message
                    status_parts = []
                    status_parts.append(f"Gear={mock_data['Gear']}")
                    status_parts.append(f"Speed={mock_data['Speed']}{mock_data['SpeedUnit']}")
                    status_parts.append(f"RPM={mock_data['RPM']}")
                    status_parts.append(f"Temp={mock_data['AmbientTemperature']}°C")
                    status_parts.append(f"Battery={mock_data['Battery']}%")
                    status_parts.append(f"Range={mock_data['Range']}km")
                    
                    add_to_terminal(f"📡 Mock data sent: {', '.join(status_parts)}")
                
                # Wait 2 seconds before next send
                time.sleep(2)
                
            except Exception as e:
                add_to_terminal(f"✗ Mock data error: {e}", "red")
                break

    def start_mock_data():
        """Start sending mock data"""
        nonlocal mock_data_running, mock_data_thread
        if not mqtt_connected:
            add_to_terminal("✗ Cannot start mock data: MQTT not connected", "red")
            return
        
        if mock_data_running:
            add_to_terminal("ℹ Mock data already running", "blue")
            return
        
        mock_data_running = True
        mock_data_thread = threading.Thread(target=mock_data_loop, daemon=True)
        mock_data_thread.start()
        
        mock_data_btn.config(text="Stop Mock Data", command=stop_mock_data)
        add_to_terminal("✓ Mock data started - sending every 2 seconds", "green")

    def stop_mock_data():
        """Stop sending mock data"""
        nonlocal mock_data_running
        mock_data_running = False
        mock_data_btn.config(text="Start Mock Data", command=start_mock_data)
        add_to_terminal("✓ Mock data stopped", "blue")

    def show_login_window():
        """Show secure login window for MQTT credentials"""
        nonlocal mqtt_runtime_username, mqtt_runtime_password
        
        # Create login window
        login_window = tk.Toplevel(root)
        login_window.title("MQTT Broker Authentication (Optional)")
        login_window.geometry("400x300")
        login_window.resizable(False, False)
        login_window.transient(root)  # Make it modal
        login_window.grab_set()  # Focus on this window
        
        # Center the window
        login_window.update_idletasks()
        x = (login_window.winfo_screenwidth() // 2) - (400 // 2)
        y = (login_window.winfo_screenheight() // 2) - (300 // 2)
        login_window.geometry(f"400x300+{x}+{y}")
        
        # Main frame
        main_frame = ttk.Frame(login_window, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = ttk.Label(main_frame, text="MQTT Broker Authentication (Optional)", font=("TkDefaultFont", 12, "bold"))
        title_label.pack(pady=(0, 10))
        
        # Subtitle
        subtitle_label = ttk.Label(main_frame, text="Leave empty for brokers that don't require authentication", font=("TkDefaultFont", 9), foreground="gray")
        subtitle_label.pack(pady=(0, 15))
        
        # Username field
        username_label = ttk.Label(main_frame, text="Username:")
        username_label.pack(anchor="w", pady=(0, 5))
        username_entry = ttk.Entry(main_frame, width=30)
        username_entry.pack(pady=(0, 10), fill=tk.X)
        
        # Password field
        password_label = ttk.Label(main_frame, text="Password:")
        password_label.pack(anchor="w", pady=(0, 5))
        password_entry = ttk.Entry(main_frame, width=30, show="*")
        password_entry.pack(pady=(0, 15), fill=tk.X)
        
        # Buttons frame
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill=tk.X, pady=(10, 20))
        
        def on_login():
            nonlocal mqtt_runtime_username, mqtt_runtime_password
            username = username_entry.get().strip()
            password = password_entry.get()
            
            # Store credentials in memory (can be empty for anonymous connections)
            mqtt_runtime_username = username if username else None
            mqtt_runtime_password = password if password else None
            
            # Update the GUI fields
            if username:
                mqtt_username_var.set(username)
                mqtt_password_var.set("••••••••")  # Show masked password
            else:
                mqtt_username_var.set("Anonymous connection")
                mqtt_password_var.set("")
            
            # Close login window
            login_window.destroy()
            
            # Show success message
            if username:
                add_to_terminal("✓ MQTT credentials set successfully")
            else:
                add_to_terminal("✓ Anonymous MQTT connection configured")
        
        def on_clear():
            nonlocal mqtt_runtime_username, mqtt_runtime_password
            mqtt_runtime_username = None
            mqtt_runtime_password = None
            mqtt_username_var.set("No credentials set")
            mqtt_password_var.set("")
            login_window.destroy()
            add_to_terminal("✓ MQTT credentials cleared - using anonymous connection")
        
        def on_cancel():
            login_window.destroy()
        
        # Buttons
        ttk.Button(buttons_frame, text="Set Credentials", command=on_login).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(buttons_frame, text="Clear", command=on_clear).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(buttons_frame, text="Cancel", command=on_cancel).pack(side=tk.LEFT)
        
        # Focus on password field
        password_entry.focus()
        
        # Bind Enter key to login
        login_window.bind('<Return>', lambda e: on_login())

    def on_status(msg: str) -> None:
        status_var.set(msg)
        
        # Update MQTT status panel
        if "MQTT" in msg:
            if "connected" in msg.lower():
                mqtt_status_var.set("✓ Connected")
                mqtt_error_var.set("")
            elif "failed" in msg.lower() or "error" in msg.lower():
                mqtt_status_var.set("✗ Error")
                mqtt_error_var.set(msg)
            elif "disconnected" in msg.lower():
                mqtt_status_var.set("✗ Disconnected")
                mqtt_error_var.set(msg)
            elif "published" in msg.lower():
                mqtt_status_var.set("✓ Connected")
                mqtt_error_var.set("")

    file_transport = None
    mqtt_transport = None

    mode = cfg.get("mode", "file")
    flatten_output = bool(cfg.get("flatten_output", True))

    if mode in {"file", "both"}:
        fcfg = cfg.get("file", {})
        out_path = Path(fcfg.get("path", "build/output.json"))
        file_indent = int(fcfg.get("indent", 2))
        file_incremental = bool(fcfg.get("incremental", False))
        file_transport = FileOutput(out_path, indent=file_indent, ensure_dir=bool(fcfg.get("ensure_dir", True)), incremental=file_incremental)

    # MQTT transport will be created when user connects

    controller = Controller(
        tab_vars=tab_vars,
        parameters=params,
        flatten_output=flatten_output,
        file_output=file_transport,
        mqtt_output=mqtt_transport,
        on_status=on_status,
        indent=file_indent if file_transport else 2,
    )

    # Create bottom frame for output method and send button
    bottom_frame = ttk.Frame(root)
    bottom_frame.pack(fill=tk.X, padx=8, pady=8)

    # Create output mode selection frame
    output_frame = ttk.LabelFrame(bottom_frame, text="Output Method", padding=8)
    output_frame.pack(side=tk.LEFT, padx=(0, 16))

    # Create radio buttons for output mode
    output_mode_var = tk.StringVar(value="file")

    file_radio = ttk.Radiobutton(
        output_frame,
        text="Save to File",
        variable=output_mode_var,
        value="file"
    )
    file_radio.pack(side=tk.LEFT, padx=(0, 16))

    mqtt_radio = ttk.Radiobutton(
        output_frame,
        text="Send via MQTT",
        variable=output_mode_var,
        value="mqtt"
    )
    mqtt_radio.pack(side=tk.LEFT)

    # MQTT broker info
    mqtt_info_var = tk.StringVar()
    if mqtt_transport:
        mqtt_cfg = mqtt_transport._cfg
        mqtt_info_var.set(f"Broker: {mqtt_cfg.broker}:{mqtt_cfg.port} | Topic: {mqtt_cfg.topic}")
    else:
        mqtt_info_var.set("MQTT not configured")

    # Initialize controller (will be updated with terminal callback later)
    controller = Controller(
        tab_vars=tab_vars,
        parameters=params,
        flatten_output=flatten_output,
        file_output=file_transport,
        mqtt_output=mqtt_transport,
        on_status=on_status,
        indent=file_indent if file_transport else 2,
    )

    def on_send() -> None:
        send_btn.config(state=tk.DISABLED)
        status_var.set("Sending…")
        selected_mode = output_mode_var.get()
        controller.send(selected_mode)
        root.after(1000, lambda: send_btn.config(state=tk.NORMAL))

    # Mock data button (initially disabled)
    mock_data_btn = ttk.Button(bottom_frame, text="Start Mock Data", command=start_mock_data, state=tk.DISABLED)
    mock_data_btn.pack(side=tk.RIGHT, padx=(0, 8))
    
    send_btn = ttk.Button(bottom_frame, text="Send", command=on_send)
    send_btn.pack(side=tk.RIGHT)

    # Create MQTT settings panel (initially hidden)
    mqtt_settings_frame = ttk.LabelFrame(root, text="MQTT Settings", padding=8)
    
    # MQTT settings variables - always use config values
    mqtt_broker_var = tk.StringVar(value=mqtt_cfg.get("broker", "localhost"))
    mqtt_port_var = tk.StringVar(value=str(mqtt_cfg.get("port", 1883)))
    mqtt_topic_var = tk.StringVar(value=mqtt_cfg.get("topic", "vehicle/parameters"))
    mqtt_qos_var = tk.StringVar(value=str(mqtt_cfg.get("qos", 1)))
    mqtt_username_var = tk.StringVar(value="No credentials set")
    mqtt_password_var = tk.StringVar(value="")
    
    # Settings grid
    settings_grid = ttk.Frame(mqtt_settings_frame)
    settings_grid.pack(fill=tk.X, pady=(0, 8))
    
    # Left side - Broker, Port, Topic, QoS (vertical arrangement)
    left_frame = ttk.Frame(settings_grid)
    left_frame.grid(row=0, column=0, sticky="w")
    
    # Broker IP
    ttk.Label(left_frame, text="Broker IP:").grid(row=0, column=0, sticky="w", padx=(0, 8))
    broker_entry = ttk.Entry(left_frame, textvariable=mqtt_broker_var, width=70)
    broker_entry.grid(row=0, column=1, sticky="w", padx=(0, 16))
    
    # Port
    ttk.Label(left_frame, text="Port:").grid(row=1, column=0, sticky="w", padx=(0, 8))
    port_entry = ttk.Entry(left_frame, textvariable=mqtt_port_var, width=8)
    port_entry.grid(row=1, column=1, sticky="w", padx=(0, 16))
    
    # Topic
    ttk.Label(left_frame, text="Topic:").grid(row=2, column=0, sticky="w", padx=(0, 8))
    topic_entry = ttk.Entry(left_frame, textvariable=mqtt_topic_var, width=20)
    topic_entry.grid(row=2, column=1, sticky="w", padx=(0, 16))
    
    # QoS
    ttk.Label(left_frame, text="QoS:").grid(row=3, column=0, sticky="w", padx=(0, 8))
    qos_combo = ttk.Combobox(left_frame, textvariable=mqtt_qos_var, width=6, values=["0", "1", "2"])
    qos_combo.grid(row=3, column=1, sticky="w")
    
    # Right side - Login and User sections
    right_frame = ttk.Frame(settings_grid)
    right_frame.grid(row=0, column=1, sticky="e", padx=(32, 0))
    
    # Login button
    login_btn = ttk.Button(right_frame, text="Login", command=show_login_window)
    login_btn.grid(row=0, column=0, pady=(0, 10), sticky="w")
    
    # Username display (read-only)
    ttk.Label(right_frame, text="User:").grid(row=1, column=0, sticky="w", padx=(0, 8))
    username_display = ttk.Label(right_frame, textvariable=mqtt_username_var, foreground="gray")
    username_display.grid(row=1, column=1, sticky="w")
    
    # Right side - Status and Connect button
    status_frame = ttk.Frame(settings_grid)
    status_frame.grid(row=0, column=2, sticky="e", padx=(32, 0))
    
    # Status indicator
    status_indicator_frame = ttk.Frame(status_frame)
    status_indicator_frame.grid(row=0, column=0, sticky="e", padx=(0, 16))
    
    # Status circle (using a label with colored text)
    mqtt_status_circle = tk.Label(status_indicator_frame, text="●", font=("Arial", 16), fg="red")
    mqtt_status_circle.grid(row=0, column=0, padx=(0, 8))
    
    # Status text
    mqtt_status_text = tk.Label(status_indicator_frame, text="Not Connected", font=("TkDefaultFont", 9))
    mqtt_status_text.grid(row=0, column=1)
    
    # Centralized button state management
    def update_connect_button():
        """Update button text and command based on current state"""
        if mqtt_connecting:
            connect_btn.config(text="Cancel", command=cancel_mqtt_connection)
        elif mqtt_connected:
            connect_btn.config(text="Disconnect", command=disconnect_mqtt)
        else:
            connect_btn.config(text="Connect", command=connect_mqtt)
    
    # Connect/Disconnect button
    connect_btn = ttk.Button(status_frame, text="Connect")
    connect_btn.grid(row=0, column=1, sticky="e")
    
    # Function to save settings to config file
    def save_mqtt_config():
        try:
            # Load current broker config
            broker_config_path = get_resource_path("config/mqtt_config.json")
            try:
                with open(broker_config_path, 'r') as f:
                    broker_data = json.load(f)
            except FileNotFoundError:
                # Create default broker config if it doesn't exist
                broker_data = {
                    "broker": "localhost",
                    "port": 1883,
                    "topic": "vehicle/parameters",
                    "qos": 1,
                    "retain": False,
                    "client_id": "cluster_data_injector",
                    "keepalive": 60,
                    "username": None,
                    "password": None,
                    "transport": "tcp",
                    "tls": {"enabled": False}
                }
            
            # Update MQTT settings (excluding credentials for security)
            broker_data["broker"] = mqtt_broker_var.get()
            broker_data["port"] = int(mqtt_port_var.get())
            broker_data["topic"] = mqtt_topic_var.get()
            broker_data["qos"] = int(mqtt_qos_var.get())
            # Username and password are not saved for security reasons
            
            # Save updated broker config
            with open(broker_config_path, 'w') as f:
                json.dump(broker_data, f, indent=2)
            
            add_to_terminal("✓ Settings saved to MQTT config file")
            
        except Exception as e:
            add_to_terminal(f"✗ Failed to save settings: {e}", "red")
    
    # Function to disconnect MQTT
    def disconnect_mqtt():
        nonlocal mqtt_transport, mqtt_connected, mqtt_connecting
        try:
            if mqtt_transport:
                add_to_terminal("Disconnecting from MQTT broker...")
                mqtt_transport.disconnect()
                mqtt_transport = None
                controller._mqtt_output = None
                mqtt_connected = False
                mqtt_connecting = False
                mqtt_status_circle.config(fg="red")
                mqtt_status_text.config(text="Not Connected")
                update_connect_button()
                # Stop mock data and disable button
                if mock_data_running:
                    stop_mock_data()
                mock_data_btn.config(state=tk.DISABLED)
                add_to_terminal("✓ Disconnected from MQTT broker")
            else:
                add_to_terminal("ℹ No active MQTT connection to disconnect")
        except Exception as e:
            add_to_terminal(f"✗ Disconnect failed: {e}", "red")
            # Force reset connection state even if disconnect fails
            mqtt_connected = False
            mqtt_connecting = False
            mqtt_status_circle.config(fg="red")
            mqtt_status_text.config(text="Not Connected")
            update_connect_button()
            # Stop mock data and disable button
            if mock_data_running:
                stop_mock_data()
            mock_data_btn.config(state=tk.DISABLED)

    # Function to cancel MQTT connection attempt
    def cancel_mqtt_connection():
        nonlocal mqtt_transport, mqtt_connecting
        try:
            add_to_terminal("Cancelling MQTT connection attempt...")
            if mqtt_transport:
                mqtt_transport.disconnect()
                mqtt_transport = None
                controller._mqtt_output = None
            mqtt_connecting = False
            mqtt_status_circle.config(fg="red")
            mqtt_status_text.config(text="Not Connected")
            update_connect_button()
            add_to_terminal("✓ Connection attempt cancelled")
        except Exception as e:
            add_to_terminal(f"✗ Cancel failed: {e}", "red")
            mqtt_connecting = False
            mqtt_status_circle.config(fg="red")
            mqtt_status_text.config(text="Not Connected")
            update_connect_button()

    # Function to connect MQTT with new settings
    def connect_mqtt():
        nonlocal mqtt_transport, mqtt_connected, mqtt_connecting
        try:
            # Check if already connecting
            if mqtt_connecting:
                add_to_terminal("ℹ Connection already in progress, please wait...")
                return
            
            # Set connecting state
            mqtt_connecting = True
            update_connect_button()
            
            # Show waiting status
            mqtt_status_circle.config(fg="orange")
            mqtt_status_text.config(text="Waiting...")
            add_to_terminal("Attempting to connect to MQTT broker...")
            
            # Save settings to config file
            save_mqtt_config()
            
            # Disconnect existing connection
            if mqtt_transport:
                mqtt_transport.disconnect()
                mqtt_transport = None
                controller._mqtt_output = None
            
            # Create new config with updated settings and runtime credentials only
            new_cfg = MQTTConfig(
                broker=mqtt_broker_var.get(),
                port=int(mqtt_port_var.get()),
                topic=mqtt_topic_var.get(),
                qos=int(mqtt_qos_var.get()),
                retain=mqtt_cfg.get("retain", False),
                client_id=mqtt_cfg.get("client_id", "cluster_data_injector"),
                keepalive=mqtt_cfg.get("keepalive", 60),
                username=mqtt_runtime_username,  # Only use runtime credentials
                password=mqtt_runtime_password,  # Only use runtime credentials
                transport=mqtt_cfg.get("transport", "tcp"),
                tls_enabled=mqtt_cfg.get("tls", {}).get("enabled", False),
                tls_ca_certs=mqtt_cfg.get("tls", {}).get("ca_certs"),
                tls_certfile=mqtt_cfg.get("tls", {}).get("certfile"),
                tls_keyfile=mqtt_cfg.get("tls", {}).get("keyfile"),
                tls_insecure=mqtt_cfg.get("tls", {}).get("insecure", False),
            )
            
            # Create new MQTT transport
            mqtt_transport = MQTTOutput(new_cfg, on_status=on_status_with_terminal)
            
            # Update controller
            controller._mqtt_output = mqtt_transport
            
            # Connect in a separate thread to avoid blocking UI
            def connect_thread():
                nonlocal mqtt_connecting
                try:
                    mqtt_transport.connect()
                except Exception as e:
                    # Handle connection errors in the thread - schedule UI update on main thread
                    if mqtt_connecting:  # Only update if still connecting
                        def update_ui_on_error():
                            nonlocal mqtt_connecting
                            mqtt_connecting = False
                            mqtt_status_circle.config(fg="red")
                            mqtt_status_text.config(text="Not Connected")
                            update_connect_button()
                            add_to_terminal(f"✗ Connection failed: {e}", "red")
                        
                        # Schedule UI update on main thread
                        root.after(0, update_ui_on_error)
            
            import threading
            threading.Thread(target=connect_thread, daemon=True).start()
            
            add_to_terminal("✓ MQTT settings updated successfully")
            # Connection state will be updated by the callback when connection is established
            
        except Exception as e:
            mqtt_connecting = False
            mqtt_status_circle.config(fg="red")
            mqtt_status_text.config(text="Not Connected")
            update_connect_button()
            add_to_terminal(f"✗ Connection failed: {e}", "red")
            # Stop any connection attempts
            if mqtt_transport:
                mqtt_transport.disconnect()
                mqtt_transport = None
                controller._mqtt_output = None
    
    # Create MQTT terminal panel (initially hidden)
    mqtt_terminal_frame = ttk.LabelFrame(root, text="MQTT Terminal", padding=4)
    
    # Terminal-style text widget with scrollbar
    terminal_text = tk.Text(
        mqtt_terminal_frame, 
        height=12, 
        width=80, 
        font=("Consolas", 9),
        bg="black", 
        fg="green",
        insertbackground="green",
        state=tk.DISABLED,
        wrap=tk.WORD
    )
    terminal_scrollbar = ttk.Scrollbar(mqtt_terminal_frame, orient=tk.VERTICAL, command=terminal_text.yview)
    terminal_text.configure(yscrollcommand=terminal_scrollbar.set)
    
    terminal_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    terminal_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    # Function to add text to terminal
    def add_to_terminal(text: str, color: str = "green") -> None:
        terminal_text.config(state=tk.NORMAL)
        terminal_text.insert(tk.END, f"[{time.strftime('%H:%M:%S')}] {text}\n")
        terminal_text.config(state=tk.DISABLED)
        terminal_text.see(tk.END)
    
    # Function to toggle MQTT panels visibility
    def toggle_mqtt_panels() -> None:
        if output_mode_var.get() == "mqtt":
            mqtt_settings_frame.pack(fill=tk.X, padx=8, pady=(0, 4))
            mqtt_terminal_frame.pack(fill=tk.X, padx=8, pady=(0, 8))
            # Add initial info to terminal
            add_to_terminal(f"MQTT Configuration: {mqtt_info_var.get()}")
            add_to_terminal("Waiting connection...")
        else:
            mqtt_settings_frame.pack_forget()
            mqtt_terminal_frame.pack_forget()
    
    # Bind radio button changes to toggle panels
    output_mode_var.trace('w', lambda *args: toggle_mqtt_panels())
    
    # Update status callback to also log to terminal and update status indicator
    def on_status_with_terminal(msg: str) -> None:
        nonlocal mqtt_connected, mqtt_connecting
        on_status(msg)
        
        # Schedule UI updates on main thread to avoid thread safety issues
        def update_ui_on_main_thread():
            nonlocal mqtt_connected, mqtt_connecting
            
            # Log MQTT messages to terminal and update status indicator
            # Check for MQTT-related messages (broker info, connected, etc.)
            if "MQTT" in msg or "Connected to" in msg or "connection" in msg.lower():
                if "connected" in msg.lower() and not mqtt_connected:
                    # Extract broker info from the message
                    broker_info = msg.replace("✓ ", "").replace("MQTT ", "")
                    add_to_terminal(f"✓ Connection successful: {broker_info}", "green")
                    mqtt_status_circle.config(fg="green")
                    mqtt_status_text.config(text="Connected")
                    mqtt_connected = True
                    mqtt_connecting = False
                    update_connect_button()
                    # Enable mock data button when connected
                    mock_data_btn.config(state=tk.NORMAL)
                elif "connection failed" in msg.lower() or "error" in msg.lower():
                    add_to_terminal(f"✗ {msg}", "red")
                    mqtt_status_circle.config(fg="red")
                    mqtt_status_text.config(text="Not Connected")
                    mqtt_connected = False
                    mqtt_connecting = False
                    update_connect_button()
                    # Disable mock data button when disconnected
                    mock_data_btn.config(state=tk.DISABLED)
                    if mock_data_running:
                        stop_mock_data()
                elif "disconnected" in msg.lower():
                    add_to_terminal(f"✗ {msg}", "red")
                    mqtt_status_circle.config(fg="red")
                    mqtt_status_text.config(text="Not Connected")
                    mqtt_connected = False
                    mqtt_connecting = False
                    update_connect_button()
                    # Disable mock data button when disconnected
                    mock_data_btn.config(state=tk.DISABLED)
                    if mock_data_running:
                        stop_mock_data()
                elif "published" in msg.lower():
                    add_to_terminal("✓ Message published successfully", "green")
                    # Don't change connection status for publish messages
                elif "waiting" in msg.lower() or "attempting" in msg.lower():
                    mqtt_status_circle.config(fg="orange")
                    mqtt_status_text.config(text="Waiting...")
        
        # Schedule UI update on main thread
        root.after(0, update_ui_on_main_thread)
    
    # Update controller to use terminal callback
    controller._on_status = on_status_with_terminal

    # Initialize button state after all functions are defined
    update_connect_button()

    root.mainloop()


if __name__ == "__main__":
    main()


