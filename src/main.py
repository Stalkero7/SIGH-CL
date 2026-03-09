"""
Main: Punto de entrada para la aplicación SIGH-CL
"""

import sys
import os
from pathlib import Path

# Add parent directory to path for imports when running directly
if __name__ == "__main__":
    # Get the directory containing this script
    current_dir = Path(__file__).parent
    # Add parent directory (project root) to sys.path
    parent_dir = current_dir.parent
    if str(parent_dir) not in sys.path:
        sys.path.insert(0, str(parent_dir))

import tkinter as tk
from src.data_manager import DataManager
from src.gui_manager import GUIManager
from src.scheduler_engine import SchedulerEngine

def main():
    root = tk.Tk()
    data_manager = DataManager()
    scheduler_engine = SchedulerEngine()
    gui = GUIManager(root, data_manager, scheduler_engine)
    root.mainloop()

if __name__ == "__main__":
    main()