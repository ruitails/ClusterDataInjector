"""ClusterDataInjector - Vehicle parameter collection GUI.

A Tkinter-based GUI application for collecting vehicle parameters
and outputting them to file or MQTT based on configuration.
"""

__version__ = "1.0.0"
__author__ = "Rui Teixeira"

from .main import main

__all__ = ["main", "__version__"]
