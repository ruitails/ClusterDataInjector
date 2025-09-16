"""
MQTT panels for ClusterDataInjector.

This module contains MQTT settings and terminal panels including:
- MQTT connection settings
- Authentication dialog
- Connection status display
- Terminal output
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Any, Dict, Optional, Callable

from ..core.app_controller import AppController


class MQTTSettingsPanel:
    """MQTT settings panel with connection controls."""
    
    def __init__(
        self, 
        parent: tk.Widget, 
        app_controller: AppController,
        on_connection_changed: Optional[Callable[[bool], None]] = None
    ) -> None:
        """Initialize MQTT settings panel."""
        self.parent = parent
        self.app_controller = app_controller
        self.on_connection_changed = on_connection_changed
        
        # Create main frame
        self.frame = ttk.LabelFrame(parent, text="MQTT Settings", padding=8)
        
        # MQTT settings variables
        mqtt_config = app_controller.config_manager.mqtt_config
        self.mqtt_broker_var = tk.StringVar(value=mqtt_config.get("broker", "localhost"))
        self.mqtt_port_var = tk.StringVar(value=str(mqtt_config.get("port", 1883)))
        self.mqtt_topic_var = tk.StringVar(value=mqtt_config.get("topic", "vehicle/parameters"))
        self.mqtt_qos_var = tk.StringVar(value=str(mqtt_config.get("qos", 1)))
        self.mqtt_username_var = tk.StringVar(value="No credentials set")
        self.mqtt_password_var = tk.StringVar(value="")
        
        # Runtime credentials (not stored in files)
        self.runtime_username: Optional[str] = None
        self.runtime_password: Optional[str] = None
        
        # Connection state
        self.connected = False
        self.connecting = False
        
        # Build UI
        self._build_ui()
    
    def _build_ui(self) -> None:
        """Build the MQTT settings UI."""
        # Settings grid
        settings_grid = ttk.Frame(self.frame)
        settings_grid.pack(fill=tk.X, pady=(0, 8))
        
        # Left side - Broker, Port, Topic, QoS
        left_frame = ttk.Frame(settings_grid)
        left_frame.grid(row=0, column=0, sticky="w")
        
        # Broker IP
        ttk.Label(left_frame, text="Broker IP:").grid(row=0, column=0, sticky="w", padx=(0, 8))
        broker_entry = ttk.Entry(left_frame, textvariable=self.mqtt_broker_var, width=20)
        broker_entry.grid(row=0, column=1, sticky="w", padx=(0, 16))
        
        # Port
        ttk.Label(left_frame, text="Port:").grid(row=1, column=0, sticky="w", padx=(0, 8))
        port_entry = ttk.Entry(left_frame, textvariable=self.mqtt_port_var, width=8)
        port_entry.grid(row=1, column=1, sticky="w", padx=(0, 16))
        
        # Topic
        ttk.Label(left_frame, text="Topic:").grid(row=2, column=0, sticky="w", padx=(0, 8))
        topic_entry = ttk.Entry(left_frame, textvariable=self.mqtt_topic_var, width=20)
        topic_entry.grid(row=2, column=1, sticky="w", padx=(0, 16))
        
        # QoS
        ttk.Label(left_frame, text="QoS:").grid(row=3, column=0, sticky="w", padx=(0, 8))
        qos_combo = ttk.Combobox(left_frame, textvariable=self.mqtt_qos_var, width=6, values=["0", "1", "2"])
        qos_combo.grid(row=3, column=1, sticky="w")
        
        # Right side - Login and User sections
        right_frame = ttk.Frame(settings_grid)
        right_frame.grid(row=0, column=1, sticky="e", padx=(32, 0))
        
        # Login button
        self.login_btn = ttk.Button(right_frame, text="Login", command=self._show_login_window)
        self.login_btn.grid(row=0, column=0, pady=(0, 10), sticky="w")
        
        # Username display (read-only)
        ttk.Label(right_frame, text="User:").grid(row=1, column=0, sticky="w", padx=(0, 8))
        self.username_display = ttk.Label(right_frame, textvariable=self.mqtt_username_var, foreground="gray")
        self.username_display.grid(row=1, column=1, sticky="w")
        
        # Status and Connect button
        status_frame = ttk.Frame(settings_grid)
        status_frame.grid(row=0, column=2, sticky="e", padx=(32, 0))
        
        # Status indicator
        status_indicator_frame = ttk.Frame(status_frame)
        status_indicator_frame.grid(row=0, column=0, sticky="e", padx=(0, 16))
        
        # Status circle
        self.status_circle = tk.Label(status_indicator_frame, text="●", font=("Arial", 16), fg="red")
        self.status_circle.grid(row=0, column=0, padx=(0, 8))
        
        # Status text
        self.status_text = tk.Label(status_indicator_frame, text="Not Connected", font=("TkDefaultFont", 9))
        self.status_text.grid(row=0, column=1)
        
        # Connect/Disconnect button
        self.connect_btn = ttk.Button(status_frame, text="Connect", command=self._connect_mqtt)
        self.connect_btn.grid(row=0, column=1, sticky="e")
    
    def _show_login_window(self) -> None:
        """Show secure login window for MQTT credentials."""
        # Create login window
        login_window = tk.Toplevel(self.parent)
        login_window.title("MQTT Broker Authentication (Optional)")
        login_window.geometry("400x300")
        login_window.resizable(False, False)
        login_window.transient(self.parent)
        login_window.grab_set()
        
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
            username = username_entry.get().strip()
            password = password_entry.get()
            
            # Store credentials in memory
            self.runtime_username = username if username else None
            self.runtime_password = password if password else None
            
            # Update the GUI fields
            if username:
                self.mqtt_username_var.set(username)
                self.mqtt_password_var.set("••••••••")
            else:
                self.mqtt_username_var.set("Anonymous connection")
                self.mqtt_password_var.set("")
            
            login_window.destroy()
        
        def on_clear():
            self.runtime_username = None
            self.runtime_password = None
            self.mqtt_username_var.set("No credentials set")
            self.mqtt_password_var.set("")
            login_window.destroy()
        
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
    
    def _connect_mqtt(self) -> None:
        """Connect to MQTT broker."""
        if self.connecting:
            self._cancel_connection()
        elif self.connected:
            self._disconnect_mqtt()
        else:
            self._start_connection()
    
    def _start_connection(self) -> None:
        """Start MQTT connection."""
        self.connecting = True
        self._update_connect_button()
        
        # Show waiting status
        self.status_circle.config(fg="orange")
        self.status_text.config(text="Connecting...")
        
        # Save settings
        self._save_settings()
        
        # Get broker settings
        broker_settings = {
            "broker": self.mqtt_broker_var.get(),
            "port": int(self.mqtt_port_var.get()),
            "topic": self.mqtt_topic_var.get(),
            "qos": int(self.mqtt_qos_var.get()),
        }
        
        # Get credentials
        credentials = None
        if self.runtime_username or self.runtime_password:
            credentials = {
                "username": self.runtime_username,
                "password": self.runtime_password
            }
        
        # Connect
        self.app_controller.connect_mqtt(broker_settings, credentials)
    
    def _disconnect_mqtt(self) -> None:
        """Disconnect from MQTT broker."""
        self.app_controller.disconnect_mqtt()
        self.connected = False
        self.connecting = False
        self._update_connect_button()
        self._update_status_indicator()
    
    def _cancel_connection(self) -> None:
        """Cancel MQTT connection attempt."""
        self.connecting = False
        self._update_connect_button()
        self._update_status_indicator()
    
    def _save_settings(self) -> None:
        """Save MQTT settings to config file."""
        try:
            broker_settings = {
                "broker": self.mqtt_broker_var.get(),
                "port": int(self.mqtt_port_var.get()),
                "topic": self.mqtt_topic_var.get(),
                "qos": int(self.mqtt_qos_var.get()),
            }
            self.app_controller.config_manager.save_mqtt_config(broker_settings)
        except Exception as e:
            print(f"Failed to save MQTT settings: {e}")
    
    def _update_connect_button(self) -> None:
        """Update connect button text and command."""
        if self.connecting:
            self.connect_btn.config(text="Cancel", command=self._cancel_connection)
        elif self.connected:
            self.connect_btn.config(text="Disconnect", command=self._disconnect_mqtt)
        else:
            self.connect_btn.config(text="Connect", command=self._start_connection)
    
    def _update_status_indicator(self) -> None:
        """Update status indicator based on connection state."""
        if self.connected:
            self.status_circle.config(fg="green")
            self.status_text.config(text="Connected")
        elif self.connecting:
            self.status_circle.config(fg="orange")
            self.status_text.config(text="Connecting...")
        else:
            self.status_circle.config(fg="red")
            self.status_text.config(text="Not Connected")
    
    def update_connection_status(self, connected: bool) -> None:
        """Update connection status from external source."""
        self.connected = connected
        self.connecting = False
        self._update_connect_button()
        self._update_status_indicator()
        
        if self.on_connection_changed:
            self.on_connection_changed(connected)
    
    def show(self) -> None:
        """Show the MQTT settings panel."""
        self.frame.pack(fill=tk.X, padx=8, pady=(0, 4))
    
    def hide(self) -> None:
        """Hide the MQTT settings panel."""
        self.frame.pack_forget()


class MQTTTerminalPanel:
    """MQTT terminal panel for displaying connection status and messages."""
    
    def __init__(self, parent: tk.Widget) -> None:
        """Initialize MQTT terminal panel."""
        self.parent = parent
        
        # Create main frame
        self.frame = ttk.LabelFrame(parent, text="MQTT Terminal", padding=4)
        
        # Terminal-style text widget with scrollbar
        self.terminal_text = tk.Text(
            self.frame, 
            height=12, 
            width=80, 
            font=("Consolas", 9),
            bg="black", 
            fg="green",
            insertbackground="green",
            state=tk.DISABLED,
            wrap=tk.WORD
        )
        terminal_scrollbar = ttk.Scrollbar(self.frame, orient=tk.VERTICAL, command=self.terminal_text.yview)
        self.terminal_text.configure(yscrollcommand=terminal_scrollbar.set)
        
        self.terminal_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        terminal_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def add_message(self, message: str, color: str = "green") -> None:
        """Add message to terminal."""
        import time
        
        self.terminal_text.config(state=tk.NORMAL)
        self.terminal_text.insert(tk.END, f"[{time.strftime('%H:%M:%S')}] {message}\n")
        self.terminal_text.config(state=tk.DISABLED)
        self.terminal_text.see(tk.END)
    
    def show(self) -> None:
        """Show the MQTT terminal panel."""
        self.frame.pack(fill=tk.X, padx=8, pady=(0, 8))
    
    def hide(self) -> None:
        """Hide the MQTT terminal panel."""
        self.frame.pack_forget()
