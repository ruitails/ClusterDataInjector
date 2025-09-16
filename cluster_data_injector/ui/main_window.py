"""
Main window for ClusterDataInjector.

This module contains the main application window and orchestrates
all UI components including parameter forms, MQTT panels, and status display.
"""

import tkinter as tk
from tkinter import ttk
from pathlib import Path
from typing import Optional

from .parameter_forms import ParameterFormBuilder
from .mqtt_panels import MQTTSettingsPanel, MQTTTerminalPanel
from .status_display import StatusDisplay
from ..core.app_controller import AppController


class MainWindow:
    """Main application window."""
    
    def __init__(self, app_controller: AppController) -> None:
        """Initialize main window."""
        self.app_controller = app_controller
        
        # Create main window
        self.root = tk.Tk()
        self.root.title("ClusterDataInjector")
        
        # Set window icon
        self._set_icon()
        
        # Initialize UI components
        self._setup_ui()
        
        # Set status callback
        self.app_controller.set_status_callback(self._on_status)
    
    def _set_icon(self) -> None:
        """Set application icon."""
        try:
            icon_path = Path("resources/icon.ico")
            if icon_path.exists():
                self.root.iconbitmap(icon_path)
        except Exception:
            pass
    
    def _setup_ui(self) -> None:
        """Setup the main UI layout."""
        # Create main container
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create parameter forms
        self.parameter_forms = ParameterFormBuilder(
            main_frame, 
            self.app_controller.config_manager.parameters
        )
        
        # Create status display
        self.status_display = StatusDisplay(self.root)
        
        # Create MQTT panels
        self.mqtt_settings = MQTTSettingsPanel(
            self.root, 
            self.app_controller,
            self._on_mqtt_settings_changed
        )
        
        self.mqtt_terminal = MQTTTerminalPanel(self.root)
        
        # Create bottom control panel
        self._create_control_panel()
    
    def _create_control_panel(self) -> None:
        """Create the bottom control panel with output mode and send button."""
        # Create bottom frame for output method and send button
        self.bottom_frame = ttk.Frame(self.root)
        self.bottom_frame.pack(fill=tk.X, padx=8, pady=8)

        # Create output mode selection frame
        output_frame = ttk.LabelFrame(self.bottom_frame, text="Output Method", padding=8)
        output_frame.pack(side=tk.LEFT, padx=(0, 16))

        # Create radio buttons for output mode
        self.output_mode_var = tk.StringVar(value="file")

        file_radio = ttk.Radiobutton(
            output_frame,
            text="Save to File",
            variable=self.output_mode_var,
            value="file"
        )
        file_radio.pack(side=tk.LEFT, padx=(0, 16))

        mqtt_radio = ttk.Radiobutton(
            output_frame,
            text="Send via MQTT",
            variable=self.output_mode_var,
            value="mqtt"
        )
        mqtt_radio.pack(side=tk.LEFT)

        # Bind radio button changes to toggle MQTT panels
        self.output_mode_var.trace('w', lambda *args: self._toggle_mqtt_panels())

        # Create send button
        self.send_btn = ttk.Button(self.bottom_frame, text="Send", command=self._on_send)
        self.send_btn.pack(side=tk.RIGHT)
        
        # Create mock data button (initially disabled)
        self.mock_data_btn = ttk.Button(
            self.bottom_frame, 
            text="Start Mock Data", 
            command=self._on_start_mock_data, 
            state=tk.DISABLED
        )
        self.mock_data_btn.pack(side=tk.RIGHT, padx=(0, 8))
    
    def _toggle_mqtt_panels(self) -> None:
        """Toggle MQTT panels visibility based on output mode."""
        if self.output_mode_var.get() == "mqtt":
            self.mqtt_settings.show()
            self.mqtt_terminal.show()
        else:
            self.mqtt_settings.hide()
            self.mqtt_terminal.hide()
    
    def _on_send(self) -> None:
        """Handle send button click."""
        self.send_btn.config(state=tk.DISABLED)
        self.status_display.set_status("Sending…")
        
        selected_mode = self.output_mode_var.get()
        tab_vars = self.parameter_forms.get_tab_vars()
        
        self.app_controller.send_data(selected_mode, tab_vars)
        
        # Re-enable button after delay
        self.root.after(1000, lambda: self.send_btn.config(state=tk.NORMAL))
    
    def _on_start_mock_data(self) -> None:
        """Handle start mock data button click."""
        if self.app_controller.is_mock_data_running():
            self.app_controller.stop_mock_data()
            self.mock_data_btn.config(text="Start Mock Data", command=self._on_start_mock_data)
        else:
            self.app_controller.start_mock_data()
            self.mock_data_btn.config(text="Stop Mock Data", command=self._on_start_mock_data)
    
    def _on_mqtt_settings_changed(self, connected: bool) -> None:
        """Handle MQTT connection status changes."""
        if connected:
            self.mock_data_btn.config(state=tk.NORMAL)
        else:
            self.mock_data_btn.config(state=tk.DISABLED)
            if self.app_controller.is_mock_data_running():
                self.app_controller.stop_mock_data()
                self.mock_data_btn.config(text="Start Mock Data", command=self._on_start_mock_data)
    
    def _on_status(self, message: str) -> None:
        """Handle status messages."""
        self.status_display.set_status(message)
        
        # Update MQTT terminal if it's a MQTT-related message
        if "MQTT" in message or "Connected to" in message or "connection" in message.lower():
            self.mqtt_terminal.add_message(message)
    
    def run(self) -> None:
        """Run the main application loop."""
        self.root.mainloop()
