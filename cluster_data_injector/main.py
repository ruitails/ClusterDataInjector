"""
Main entry point for ClusterDataInjector.

This is the clean entry point that orchestrates the application startup
and manages the main application lifecycle.
"""

import sys
import os
from pathlib import Path

try:
    from .core import AppController, ConfigManager
    from .ui import MainWindow
except ImportError:
    # Fallback for direct execution
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent))
    
    from cluster_data_injector.core import AppController, ConfigManager
    from cluster_data_injector.ui import MainWindow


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
    """Main application entry point."""
    # Get the correct base path for resources
    if getattr(sys, 'frozen', False):
        # Running as compiled executable
        base = Path(sys.executable).parent
    else:
        # Running as script
        base = Path(__file__).parent

    # Initialize configuration manager
    config_path = Path(get_resource_path("config/config.json"))
    mqtt_config_path = Path(get_resource_path("config/mqtt_config.json"))
    parameters_path = Path(get_resource_path("config/parameters.json"))
    
    config_manager = ConfigManager(
        config_path=config_path,
        mqtt_config_path=mqtt_config_path,
        parameters_path=parameters_path
    )
    
    # Initialize application controller
    app_controller = AppController(config_manager)
    
    # Initialize and run the main window
    main_window = MainWindow(app_controller)
    main_window.run()


if __name__ == "__main__":
    main()


