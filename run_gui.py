#!/usr/bin/env python3
"""
Launcher script for Smart Agriculture DSS GUI
Allows selection between standard and enhanced versions
"""

import tkinter as tk
from tkinter import ttk, messagebox
import os
import subprocess
import sys
import os

class GUILauncher:
    """Launcher for GUI versions."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Agriculture DSS - GUI Launcher")
        self.root.geometry("500x300")
        
        # Header
        header = tk.Label(root, text="🌾 Smart Agriculture DSS", 
                         font=("Arial", 16, "bold"), bg="#1E3A8A", fg="white", pady=20)
        header.pack(fill=tk.X)
        
        # Content
        content = tk.Frame(root, padx=20, pady=20)
        content.pack(fill=tk.BOTH, expand=True)
        
        title = tk.Label(content, text="Select GUI Version", font=("Arial", 14, "bold"))
        title.pack(pady=10)
        
        info = tk.Label(content, text="Choose which interface version to launch:",
                       font=("Arial", 10), fg="#666")
        info.pack(pady=5)
        
        # Buttons
        button_frame = tk.Frame(content)
        button_frame.pack(pady=20)
        
        btn1 = tk.Button(button_frame, text="📊 Standard GUI (4 Tabs)", 
                        command=self.launch_standard, width=25, pady=10,
                        bg="#15803D", fg="white", font=("Arial", 10, "bold"))
        btn1.pack(pady=10)
        
        btn2 = tk.Button(button_frame, text="🚀 Enterprise GUI (8 Tabs)", 
                        command=self.launch_enhanced, width=25, pady=10,
                        bg="#1E3A8A", fg="white", font=("Arial", 10, "bold"))
        btn2.pack(pady=10)
        
        # Info text
        info_frame = tk.Frame(content)
        info_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        info_text = tk.Text(info_frame, height=6, width=50, wrap=tk.WORD, 
                           font=("Arial", 9), bg="#F5F5F5")
        info_text.pack(fill=tk.BOTH, expand=True)
        
        content_text = """
STANDARD GUI:
• 4-tab interface (Dashboard, Models, Prediction, Analytics)
• Lightweight and responsive
• Essential features for core functionality

ENTERPRISE GUI:
• 8-tab interface with advanced features
• Multi-farm management
• Advanced analytics and reporting
• Professional color scheme
        """
        info_text.insert(tk.END, content_text)
        info_text.config(state=tk.DISABLED)
    
    def launch_standard(self):
        """Launch standard GUI."""
        try:
            import sys
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            from src.gui import SmartAgricultureGUI
            self.root.destroy()
            root = tk.Tk()
            app = SmartAgricultureGUI(root)
            root.mainloop()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to launch standard GUI: {e}")
    
    def launch_enhanced(self):
        """Launch enhanced GUI."""
        try:
            import sys
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            from src.gui_enhanced import EnhancedSmartAgricultureGUI
            self.root.destroy()
            root = tk.Tk()
            app = EnhancedSmartAgricultureGUI(root)
            root.mainloop()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to launch enhanced GUI: {e}")


if __name__ == "__main__":
    root = tk.Tk()
    launcher = GUILauncher(root)
    root.mainloop()
