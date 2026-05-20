#!/usr/bin/env python
"""
Main entry point script for Smart Agriculture DSS
"""

import sys
import os

# Add src directory to path
src_dir = os.path.join(os.path.dirname(__file__), 'src')
sys.path.insert(0, src_dir)

from gui import main

if __name__ == "__main__":
    main()
