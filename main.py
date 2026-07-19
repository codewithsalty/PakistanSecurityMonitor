"""
Pakistan Security Monitor - Main Entry Point
Professional security monitoring system with modular architecture
"""

import sys
import os

# Add src directory to Python path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import and run the dashboard
if __name__ == "__main__":
    from ui.advanced_dashboard import main
    main()